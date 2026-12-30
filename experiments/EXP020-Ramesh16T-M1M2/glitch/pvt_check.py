from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,re,json,sys,numpy as np,itertools,csv
root=Path(__file__).resolve().parent; sim=root/'sim'; base=(sim/'low9-tt-1fF-buffered.sp').read_text()
pairs=[(x,y) for x,y in itertools.product(itertools.product([0,1],repeat=3),repeat=2) if x!=y]
seq=[x for p in pairs for x in p]
def cross(t,y,level=.35):
 k=np.where((y[:-1]-level)*(y[1:]-level)<0)[0]
 return [float(t[i]+(level-y[i])*(t[i+1]-t[i])/(y[i+1]-y[i])) for i in k]
def run(d):
 sp=sim/f'ci_delay_{d}.sp'; dat=sp.with_suffix('.dat')
 vc=re.search(r'^VC .*$',base,re.M).group()
 v=re.sub(r'([0-9.]+)p',lambda m:f'{float(m[1])+d:g}p' if float(m[1]) not in [0,33600] else m[0],vc)
 deck=base.replace(vc,v).replace(str(sim/'low9-tt-1fF-buffered.dat'),str(dat))
 sp.write_text(deck)
 with (root/'logs'/f'ci_delay_{d}.log').open('w') as f: subprocess.run([str(root/'env/usrroot/usr/bin/ngspice'),'-b',str(sp)],cwd=sim,stdout=f,stderr=subprocess.STDOUT,check=True)
 return measure(d,dat)
def measure(d,dat):
 ar=np.loadtxt(dat,skiprows=1);t=ar[:,0]*1e12
 glitches=[]; delays=[]; energies=[]; fails=0
 for i,word in enumerate(seq):
  ix=np.argmin(abs(t-((i+1)*300-20))); exp=[sum(word)%2,int(sum(word)>=2)]
  for j in (0,1): fails+=int(ar[ix,4+j]<.63 if exp[j] else ar[ix,4+j]>.07)
 for k,(a,b) in enumerate(pairs):
  start=(2*k+1)*300;sel=(t>=start)&(t<start+280); x=t[sel]-start;z=ar[sel]
  for j,(u,v) in enumerate(zip([sum(a)%2,int(sum(a)>=2)],[sum(b)%2,int(sum(b)>=2)])):
   y=z[:,4+j]; c=cross(x,y)
   if u==v:
    ex=max(y) if not v else .7-min(y)
    if ex>.35: glitches.append({'transition':''.join(map(str,a))+'->'+''.join(map(str,b)),'out':['S','CO'][j],'extreme_V':float(max(y) if not v else min(y)),'width_ps':c[-1]-c[0] if len(c)>=2 else None})
   elif c: delays.append(c[-1]-12.5)
  i0=np.argmin(abs(t-start));i1=np.argmin(abs(t-(start+300))); bb=ar[i0:i1+1]
  pwr=-.7*bb[:,6]-np.sum(bb[:,1:4]*bb[:,7:10],axis=1)-.7*bb[:,10]
  energies.append(float(np.trapezoid(pwr,bb[:,0])*1e15))
 return {'CI_delay_ps':d,'glitches':glitches,'worst_delay_from_AB_source_ps':max(delays),'mean_total_energy_fJ':float(np.mean(energies)),'failed_stable_pin_checks':fails}
def pvt(args):
 corner,load,d=args
 sp=sim/f'pvt_{corner}_{load}_d{d}.sp'; dat=sp.with_suffix('.dat')
 vc=re.search(r'^VC .*$',base,re.M).group()
 v=re.sub(r'([0-9.]+)p',lambda m:f'{float(m[1])+d:g}p' if float(m[1]) not in [0,33600] else m[0],vc)
 deck=base.replace(vc,v).replace(str(sim/'low9-tt-1fF-buffered.dat'),str(dat)).replace('asap7.lib tt','asap7.lib '+corner).replace('0 1e-15','0 '+str(load*1e-15))
 sp.write_text(deck)
 with (root/'logs'/f'pvt_{corner}_{load}_d{d}.log').open('w') as f: subprocess.run([str(root/'env/usrroot/usr/bin/ngspice'),'-b',str(sp)],cwd=sim,stdout=f,stderr=subprocess.STDOUT,check=True)
 return {'corner':corner,'load_fF':load}|measure(d,dat)
cases=[(c,l,d) for c,l in [('tt',.5),('tt',2),('ff',1),('ss',1)] for d in (0,10,15)]
with ThreadPoolExecutor(max_workers=4) as ex: r=list(ex.map(pvt,cases))
(root/'pvt_results.json').write_text(json.dumps(r,indent=2))
for k in r: print(k['corner'],k['load_fF'],k['CI_delay_ps'],'g',len(k['glitches']),'delay',k['worst_delay_from_AB_source_ps'],'E',k['mean_total_energy_fJ'],'fail',k['failed_stable_pin_checks'])
