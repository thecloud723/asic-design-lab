exec(open('decoder-optimization/scripts/analyze_corner.py').read().split('rows=[]')[0])
for top in ['dec_preff','ao222_explicit']:
 e=vcd(Path('corners/SS/run/pnr/sim')/(top+'-sdf')/'activity.vcd')
 b='tb_compare.'
 times={k:[t for t,v in vvs] for k,vvs in e.items()}
 def val(k,t):
  i=bisect.bisect_right(times[k],t)-1
  return e[k][i][1] if i>=0 else None
 prev=None;n=0
 for t,c in e[b+'clk']:
  if c!=1 or t<750000:continue
  if prev is not None:
   actual=val(b+'y_optimized',t+249000)
   if actual!=prev: print(top,n,t/1000,prev,actual,flush=True)
   n+=1
  x=val(b+'x',t);s=val(b+'sel',t);cv=val(b+'c',t)
  prev=(cv*(x-3*s))&255
