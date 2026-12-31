from pathlib import Path
import collections,bisect,re,csv
root=Path('corners')
def vcd(path):
 names=['tb_compare.clk','tb_compare.x','tb_compare.sel','tb_compare.c','tb_compare.y_original','tb_compare.y_optimized','tb_compare.dut.u_optimized.ao_out','tb_compare.dut.u_optimized.xp']
 scope=[];ids={};out=collections.defaultdict(list);t=0
 with open(path) as f:
  for line in f:
   w=line.split()
   if not w:continue
   if w[0]=='$scope':scope.append(w[2])
   elif w[0]=='$upscope':scope.pop()
   elif w[0]=='$var':
    n='.'.join(scope+[w[4]])
    if n in names:ids.setdefault(w[3],[]).append(n)
   elif w[0]=='$enddefinitions':break
  for l in f:
   l=l.strip()
   if not l:continue
   if l[0]=='#':t=int(l[1:]);continue
   if l[0]=='b':v,k=l[1:].split()
   elif l[0] in '01xz':v,k=l[0],l[1:]
   else:continue
   if k not in ids:continue
   v=None if any(c in v for c in 'xz') else int(v,2)
   for n in ids[k]:
    if not out[n] or out[n][-1][1]!=v:out[n].append((t,v))
 return out
def count(ev,shift):
 times={k:[t for t,v in vvs] for k,vvs in ev.items()}
 def val(k,t):
  i=bisect.bisect_right(times[k],t)-1
  return ev[k][i][1] if i>=0 else None
 b='tb_compare.'
 # TB first drive at 500ps -> first posedge 750ps, previous data captured one posedge later.
 cnts=[0,0];n=0;prev=None
 for t,c in ev[b+'clk']:
  if c!=1 or t<750000:continue
  if prev is not None:
   for i,k in enumerate(['y_original','y_optimized']):
    cnts[i]+=int(val(b+k,t+shift)!=prev)
   n+=1
  x=val(b+'x',t);s=val(b+'sel',t);cv=val(b+'c',t)
  prev=(cv*(x-3*s))&255
 return n,*cnts
def toggle(e):
 return sum((a^b).bit_count() for (_,a),(_,b) in zip(e,e[1:]) if a is not None and b is not None)
rows=[]
for corner in ['FF','SS']:
 for d in sorted((root/corner/'run/pnr/sim').glob('*-sdf')):
  top=d.name.removesuffix('-sdf')
  if not (d/'activity.vcd').exists() or not (d/'activity.log').exists():continue
  if 'checked=16384' not in (d/'activity.log').read_text():continue
  ev=vcd(d/'activity.vcd')
  timing=(root/corner/'run/pnr'/top/'timing.log').read_text()
  a=count(ev,200000); b=count(ev,249000)
  row=dict(corner=corner,top=top,wns=float(re.search(r'worst slack max\s+([\d.-]+)',timing)[1]),hold=float(re.search(r'worst slack min\s+([\d.-]+)',timing)[1]),samples=a[0],original_200_errors=a[1],optimized_200_errors=a[2],original_249_errors=b[1],optimized_249_errors=b[2],pre_tog=toggle(ev['tb_compare.dut.u_optimized.ao_out']),xp_tog=toggle(ev['tb_compare.dut.u_optimized.xp']))
  rows.append(row);print(row,flush=True)
with open('corner_summary.csv','w') as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
