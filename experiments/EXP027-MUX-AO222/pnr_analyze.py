from pathlib import Path
import json,re,csv,collections,math
P=Path('pnr')
# names + outputs from actual routed netlist
ports={}
for path in P.glob('*/routed.v'):
 top=path.parent.name;s=path.read_text()
 inst={}
 rx=re.compile(r'(?ms)^\s*(\w+)\s+(\S+)\s*\((\s*\.\w+\(.*?\)\s*)\);')
 for m in rx.finditer(s):
  typ,name=m.group(1),m.group(2).replace('\\','')
  pinmap=dict(re.findall(r'\.(\w+)\(([^()]*)\)',m.group(3)))
  # all library gates in this mapped design have Y, sequential cells QN
  if 'DFF' not in typ and not name.startswith('clk') and 'Y' in pinmap:inst[name]='Y'
 ports[top]=inst
def parse_vcd(path, wanted, bus_names):
 scope=[]; ids={}; widths={}; prev={}; counts=collections.Counter(); pts=collections.defaultdict(list);t=0
 with open(path) as f:
  for line in f:
   l=line.strip().split()
   if not l:continue
   if l[0]=='$scope':scope.append(l[2])
   elif l[0]=='$upscope':scope.pop()
   elif l[0]=='$var':
    n='.'.join(scope+[l[4]])
    if n in wanted:ids.setdefault(l[3],[]).append(n);widths[n]=int(l[2])
   elif l[0]=='$enddefinitions':break
  for line in f:
   l=line.strip()
   if not l:continue
   if l[0]=='#':t=int(l[1:]);continue
   if l[0] in 'bB': v,ident=l[1:].split()
   elif l[0] in '01xXzZ':v,ident=l[0],l[1:]
   else:continue
   if ident not in ids:continue
   v=None if any(x in 'xXzZ' for x in v) else int(v,2)
   for n in ids[ident]:
    old=prev.get(n)
    if old is not None and v is not None:counts[n]+=(v^old).bit_count()
    if n in bus_names and old!=v:pts[n].append((t,v))
    prev[n]=v
 assert len(widths)==len(wanted),(path,len(widths),len(wanted),list(wanted-set(widths))[:20])
 return counts,pts,widths
def parse_power(f):
 r=f.read_text()
 row=lambda k:[float(x)*1e6 for x in re.search(r'^'+k+r'\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)',r,re.M).groups()]
 return row
result=[]; examples={}
with open(P/'toggle_summary.csv','w') as f:
 w=csv.writer(f);w.writerow(['variant','mode','top','output_register_bit_toggles','pre_register_bus_bit_toggles','comb_cell_output_toggles','comb_cells_counted'])
 for var,opt in [('free','ao222_optimized'),('explicit','ao222_explicit')]:
  for mode in ['zero','sdf']:
   names={}
   for top,inst,pre,y in [('mux4_original','u_original','mux_out','y_original'),(opt,'u_optimized','ao_out','y_optimized')]:
    prefix='tb_compare.dut.'+inst+'.'
    comb={prefix+n+'.'+p for n,p in ports[top].items()}
    names[top]=(comb,prefix+pre,'tb_compare.'+y)
   wanted=set().union(*[a|{b,c} for a,b,c in names.values()]);bus=set().union(*[{b,c} for a,b,c in names.values()])
   counts,pts,widths=parse_vcd(P/'sim'/f'{var}-{mode}-activity.vcd',wanted,bus)
   for top,(comb,pre,y) in names.items():
    w.writerow([var,mode,top,counts[y],counts[pre],sum(counts[n] for n in comb),len(comb)])
    # Examples: static glitches (pre-register data bit toggles twice within one input cycle).
    if mode=='sdf' and top==opt:
     prev=None;cycles=collections.defaultdict(list)
     for t,v in pts[pre]:
      if v is not None and prev is not None:
       delta=prev^v
       for bit in range(8):
        if delta&(1<<bit):cycles[(t-250000)//500000].append((t,bit,(v>>bit)&1))
      prev=v
     for cyc,evts in sorted(cycles.items()):
      if 10<cyc<16000:
       bybit=collections.defaultdict(list)
       for e in evts:bybit[e[1]].append(e)
       good=[v for v in bybit.values() if len(v)==2 and v[0][2]!=v[1][2] and 1000<=v[1][0]-v[0][0]<=200000]
       if good:
        e=good[0];examples[var]={'cycle':cyc,'bus':pre,'pulse_bit':e[0][1],'events_fs':e[:3],'pulse_width_ps':(e[1][0]-e[0][0])/1000};break
    power=parse_power(P/'sim'/f'{var}-{mode}-{"original" if top=="mux4_original" else "optimized"}-power.log')
    result.append([var,mode,top,*power('Combinational'),power('Sequential')[3],power('Clock')[3],power('Total')[3]])
with open(P/'power_summary.csv','w') as f:
 w=csv.writer(f);w.writerow(['variant','mode','top','comb_internal_uW','comb_switching_uW','comb_leakage_uW','comb_total_uW','sequential_uW','clock_uW','total_uW']);w.writerows(result)
(P/'glitch_examples.json').write_text(json.dumps(examples,indent=2))
print('glitch examples',examples)
