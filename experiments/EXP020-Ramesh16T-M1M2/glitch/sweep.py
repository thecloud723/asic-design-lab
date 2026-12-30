import numpy as np, re, itertools, subprocess, json, csv, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
root=pathlib.Path(__file__).resolve().parent
sim=root/'sim'; base=(sim/'low9-tt-1fF-buffered.sp').read_text(); pex=(sim/'low9-tt-1fF-buffered.inc').read_text()
pairs=[((0,0,0),(0,1,1)),((0,0,1),(0,1,0)),((1,1,1),(0,1,0))]
offsets=[-60,-30,-15,-5,0,5,15,30,60]
cases=[(a,b,d) for a,b in pairs for d in offsets]
period=400; ramp=25
def pwl(k):
 prev=0; pts=[(0,0)]
 for i,(a,b,d) in enumerate(cases):
  at=2*i*period+100; bt=at+period
  if a[k]!=prev: pts.extend([(at,prev*.7),(at+ramp,a[k]*.7)]);prev=a[k]
  if b[k]!=a[k]:
   # positive offset: CI later than changed A or B. Negative: CI earlier.
   dt=d if k==2 else 0
   pts.extend([(bt+dt,prev*.7),(bt+dt+ramp,b[k]*.7)]);prev=b[k]
 pts.append((2*len(cases)*period,prev*.7))
 return ' '.join(f'{t:g}p {v:g}' for t,v in pts)
def cross(t,v,lev=.35):
 k=np.where((v[:-1]-lev)*(v[1:]-lev)<0)[0]
 return [float(t[i]+(lev-v[i])*(t[i+1]-t[i])/(v[i+1]-v[i])) for i in k]
def calc(mode):
 deck=base
 inc=sim/f'{mode}.inc'
 if mode=='schematic':
  # Keep input-driver RC unchanged; remove only FA wire parasitics.
  cdl=(root/'layout/site9/fa16_12t.cdl').read_text()
  cdl=re.sub(r'^M', 'X',cdl,flags=re.M)
  inc.write_text(cdl+pex[pex.index('.SUBCKT DRIVER_INV'):])
  deck=re.sub(r'^XFA .*$', 'XFA a b ci s co vdd 0 FA16_RAMESH_2026',deck,flags=re.M)
  probes='v(xfa.xor) v(xfa.xnor)'
 else:
  inc.write_text(pex)
  probes='v(xfa.n_internal_4) v(xfa.n_internal_5)'
 if mode=='ideal':
  deck=re.sub(r'^XD.*\n','',deck,flags=re.M)
  inputs=['a','b','ci']
 else: inputs=['ea','eb','eci']
 for ix,tag in enumerate('ABC'):
  deck=re.sub(r'^V'+tag+r' .*$',f'V{tag} {inputs[ix]} 0 PWL({pwl(ix)})',deck,flags=re.M)
 deck=re.sub(r'^\.include .*$','.include '+str(inc),deck,flags=re.M)
 deck=re.sub(r'^tran .*$','tran 0.5p '+str(2*len(cases)*period)+'p',deck,flags=re.M)
 dat=sim/f'{mode}.dat'; sp=sim/f'{mode}.sp'
 deck=re.sub(r'^wrdata .*$',f'wrdata {dat} v(a) v(b) v(ci) v(s) v(co) {probes}',deck,flags=re.M)
 sp.write_text(deck)
 with open(root/'logs'/f'{mode}.log','w') as f: result=subprocess.run([str(root/'env/usrroot/usr/bin/ngspice'),'-b',str(sp)],cwd=sim,stdout=f,stderr=subprocess.STDOUT)
 if result.returncode or not dat.exists(): raise RuntimeError(mode)
 ar=np.loadtxt(dat,skiprows=1); t=ar[:,0]*1e12; out=[]
 for k,(a,b,d) in enumerate(cases):
  bt=2*k*period+100+period
  sel=(t>=bt-80)&(t<bt+230); x=t[sel]-bt; z=ar[sel]; y=z[:,4]; val=sum(b)%2
  c=cross(x,y); lo=float(min(y)); hi=float(max(y)); ex=hi if val==0 else .7-lo
  if ex>.35 and len(c)>=2: width=c[-1]-c[0]
  else: width=0.
  cs=[cross(x,z[:,j]) for j in [1,2,3,6,7]]
  first=next(i for i in [0,1] if a[i]!=b[i]); real_skew=cs[2][0]-cs[first][0]
  final= z[-1,4:6]; e=[val,int(sum(b)>=2)]
  good=all(v>=.63 if u else v<=.07 for v,u in zip(final,e))
  out.append(dict(mode=mode,transition=''.join(map(str,a))+'->'+''.join(map(str,b)),source_skew_ps=d,actual_ci_minus_ab_ps=real_skew,s_min_V=lo,s_max_V=hi,excursion_V=ex,pulse_width_ps=width,passes_stable=good,cross_A=cs[0],cross_B=cs[1],cross_CI=cs[2],cross_XOR=cs[3],cross_XNOR=cs[4]))
 return out
with ThreadPoolExecutor(max_workers=3) as e: rows=sum(list(e.map(calc,['pex','schematic','ideal'])),[])
with open(root/'sweep.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('cases',len(rows),'stable pass',sum(r['passes_stable'] for r in rows))
for r in rows:
 if r['source_skew_ps']==0: print(r)
