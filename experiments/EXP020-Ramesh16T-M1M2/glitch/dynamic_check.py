import numpy as np,itertools,json,glob,re
from pathlib import Path
pairs=[(a,b) for a,b in itertools.product(itertools.product([0,1],repeat=3),repeat=2) if a!=b]
def crossing(x,y):
 k=np.where((y[:-1]-.35)*(y[1:]-.35)<0)[0]
 return [float(x[i]+(.35-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i])) for i in k]
def measure(p):
 a=np.loadtxt(p,skiprows=1);t=a[:,0]*1e12; result=[]
 for k,(u,v) in enumerate(pairs):
  st=(2*k+1)*300; m=(t>=st)&(t<=st+280);x=t[m]-st;z=a[m]
  for j,(i,e) in enumerate(zip([sum(u)%2,int(sum(u)>=2)],[sum(v)%2,int(sum(v)>=2)])):
   c=crossing(x,z[:,4+j]); 
   if i!=e and len(c)>1: result.append({'transition':''.join(map(str,u))+'->'+''.join(map(str,v)),'out':['S','CO'][j],'threshold_crossings_ps':c,'extra_pulse_width_ps':c[-1]-c[-2]})
 return result
r={}
for p in ['sim/low9-tt-1fF-buffered.dat']+sorted(glob.glob('sim/ci_delay_*.dat'))+sorted(glob.glob('sim/pvt_*.dat')):
 r[Path(p).stem]=measure(p)
 print(Path(p).stem,len(r[Path(p).stem]),r[Path(p).stem])
Path('dynamic_crossings.json').write_text(json.dumps(r,indent=2))
