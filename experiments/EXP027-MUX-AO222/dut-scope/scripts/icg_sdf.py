"""Convert OpenSTA SDF to per-instance Verilog specify paths and point-to-point
interconnect delays for Icarus 12. No liberty timing invented. Typ column.
This avoids Icarus 12's unsupported native INTERCONNECT annotation.
Timingcheck constraints are left to independent OpenSTA setup/hold STA.
"""
import re, pathlib, json, argparse, collections
P=pathlib.Path('pnr')
def sexpr(text):
 tokens=re.findall(r'"(?:\\.|[^"\\])*"|[^\s()]+|[()]',text)
 stack=[]; root=[]
 for t in tokens:
  if t=='(':
   a=[]; (stack[-1] if stack else root).append(a);stack.append(a)
  elif t==')': stack.pop()
  else: stack[-1].append(t)
 assert not stack and len(root)==1
 return root[0]
def ch(a,k):return next((x for x in a if isinstance(x,list) and x and x[0]==k),None)
def delay(a):
 assert len(a)==1,a
 parts=a[0].split(':');v=float(parts[1] if len(parts)==3 and parts[1] else parts[0])
 assert v>=0,v
 return format(v,'.4f')
def flatten(a): return '('+' '.join(flatten(x) if isinstance(x,list) else x for x in a)+')'
models={m.group(1):m.group(0) for m in re.finditer(r'(?ms)^module\s+(\w+)\s*\(.*?^endmodule',pathlib.Path('results/lib-models.v').read_text())}
for directory in sorted(P.glob('gated_*/routed.sdf')):
 out=directory.parent;top=out.name;sdf=sexpr(directory.read_text())
 assert ch(sdf,'TIMESCALE')==['TIMESCALE','1ps']
 cells=[x for x in sdf if isinstance(x,list) and x[0]=='CELL']
 net=(out/'routed.v').read_text()
 # Parse physical netlist cell port mappings; every instance is a flat named instance.
 rx=re.compile(r'(?ms)^\s*(\w+)\s+(\S+)\s*\((\s*\.\w+\(.*?\)\s*)\);')
 norm=lambda x:x.replace(chr(92),'')
 inst={norm(m.group(2)):[m.group(1),dict(re.findall(r'\.(\w+)\(([^()]*)\)',m.group(3)))] for m in rx.finditer(net)}
 assert len(inst)>100
 info={};inter=[];timingchecks=0;conds=0;paths=0
 for cell in cells:
  typ=ch(cell,'CELLTYPE')[1].strip('"'); name=ch(cell,'INSTANCE')[1:]
  dl=ch(cell,'DELAY'); absolute=ch(dl,'ABSOLUTE') if dl else []
  if not name:
   inter=[[e[0],norm(e[1]),norm(e[2]),*e[3:]] for e in absolute[1:] if e[0]=='INTERCONNECT']; assert typ==top;continue
  name=norm(name[0]);assert inst[name][0]==typ,(name,typ)
  tc=ch(cell,'TIMINGCHECK');timingchecks+=len(tc)-1 if tc else 0
  by_arc=collections.defaultdict(lambda:[None,[]])
  for x in absolute[1:]:
   cond=None;e=x
   if x[0]=='COND':cond=x[1:-1];e=x[-1];conds+=1
   assert e[0]=='IOPATH' and len(e)==5, e
   a,b=e[1:3];assert isinstance(a,str) and isinstance(b,str)
   pair=(delay(e[3]) if e[3] else None,delay(e[4]) if e[4] else None);paths+=1
   if cond is None:by_arc[a,b][0]=pair
   else:by_arc[a,b][1].append((flatten(cond),pair))
  info[name]=by_arc
 assert all(n in info or n.startswith('clkload') or inst[n][0].startswith('TIE') for n in inst),set(inst)-set(info)
 # For every interconnect edge, verify driver's physical net equals sink's
 # physical net. Delay to each sink is an independent assign; output port
 # delay is represented by renaming its driving pin and assigning to port.
 raw_ports={}
 for e in inter:
  _,src,dst,r,f=e
  if '/' not in dst:
   ni,pi=src.split('/'); assert inst[ni][1][pi].strip()==dst
   raw_ports[dst]='__sdf_raw_'+str(len(raw_ports))
 for port,raw in raw_ports.items():
  # find the original output driver from the edge record
  e=next(e for e in inter if e[2]==port)
  ni,pi=e[1].split('/');inst[ni][1][pi]=raw
 wires=list(raw_ports.values());assigns=[]
 for k,e in enumerate(inter):
  _,src,dst,r,f=e
  if '/' in src:
   si,sp=src.split('/');srcnet=inst[si][1][sp].strip()
  else:srcnet=src
  if '/' in dst:
   di,dp=dst.split('/');dstnet=inst[di][1][dp].strip()
   assert srcnet==dstnet or raw_ports.get(dstnet)==srcnet,(src,dst,srcnet,dstnet)
   wire='__sdf_net_'+str(k);wires.append(wire);inst[di][1][dp]=wire
  else:wire=dst;assert raw_ports[dst]==srcnet
  assigns.append('assign #('+delay(r)+','+delay(f)+') '+wire+' = '+srcnet+' ;')
 # One specify module per physical cell; name distinct across top versions.
 defs=[];newtypes={}
 for name,(typ,pins) in inst.items():
  if name not in info: newtypes[name]=typ; continue # clock dummy load with no used output
  mname='delay_'+top+'_'+re.sub(r'[^A-Za-z0-9_]','_',name);newtypes[name]=mname
  old=models[typ];code=old.replace('module '+typ+'(', 'module '+mname+'(',1)
  spec=['specify']
  for (a,b),(default,conditions) in info[name].items():
   for cond,(tr,tf) in conditions:
    if tr is None or tf is None:
     assert inst[name][0].startswith('ICG'), (name,a,b,default,tr,tf)
     assert default is not None and all(x is not None for x in default)
     tr=tr if tr is not None else default[0];tf=tf if tf is not None else default[1]
    spec.append(f'  if ({cond}) ({a} => {b}) = ({tr},{tf});')
   if default is not None:
    tr,tf=default;spec.append(f'  {"ifnone " if conditions else ""}({a} => {b}) = ({tr},{tf});')
   elif not conditions:raise AssertionError((name,a,b))
  spec.append('endspecify')
  defs.append(code.replace('endmodule','\n'+'\n'.join(spec)+'\nendmodule',1))
 def repl(m):
  name=norm(m.group(2));return '\n '+newtypes[name]+' '+m.group(2)+' '+' ('+',\n   '.join('.'+p+'('+v+' )' for p,v in inst[name][1].items())+');'
 changed=rx.sub(repl,net)
 # Insert declarations ahead of instances.
 first=re.search(r'(?m)^\s*(?:delay_'+re.escape(top)+r'_|\w+_ASAP7_)',changed);assert first
 changed=changed[:first.start()]+'\n'+'\n'.join('wire '+w+';' for w in wires)+'\n'+'\n'.join(assigns)+'\n'+changed[first.start():]
 (out/'sdf_timed.v').write_text('`timescale 1ps/1fs\n'+changed+'\n'+'\n'.join(defs))
 stats=dict(instances=len(inst),cell_sdf=len(info),no_cell_delay_instances=sorted(set(inst)-set(info)),iopath=paths,conditional_iopath=conds,unconditional_iopath=paths-conds,interconnect=len(inter),timing_constraints_sta_only=timingchecks,output_interconnect=len(raw_ports),sdf_timescale='1ps',simulation_precision='1fs',delay_column='typ',fallback='ifnone when conditional arcs exist')
 (out/'sdf_coverage.json').write_text(json.dumps(stats,indent=2)+'\n');print(top,stats)
