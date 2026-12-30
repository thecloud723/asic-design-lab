#!/usr/bin/env python3
from pathlib import Path
import numpy as np,itertools,subprocess,json,sys,re,os,sys
root=Path(__file__).resolve().parent; simenv=root.parent/'simenv'; sim=root/'sim';sim.mkdir(exist_ok=True); (sim/'.spiceinit').write_text((simenv/'spiceinit').read_text());out=root/'measurements';out.mkdir(exist_ok=True)
exe=simenv/'usrroot/usr/bin/ngspice';lib=simenv/'pdk/libs.tech/ngspice/models/asap7.lib'
label,vt,buffered,corner,loadtxt=sys.argv[1:6];buffered=bool(int(buffered));load=float(loadtxt)*1e-15
VDD=.7;period=150.;ramp=25.
states=list(itertools.product([0,1],repeat=3)); edges=[(a,b) for a,b in itertools.product(states,repeat=2) if a!=b]
# Hierholzer Euler traversal exercises each directed word change exactly once.
adj={s:[t for t in states if t!=s] for s in states}
stack=[states[0]];rev=[]
while stack:
 q=stack[-1]
 if adj[q]:stack.append(adj[q].pop())
 else:rev.append(stack.pop())
seq=rev[::-1]; transitions=[(i,seq[i-1],seq[i]) for i in range(1,len(seq))]
assert len(seq)==57 and {(a,b) for _,a,b in transitions}==set(edges)
def conv(text):
 return re.sub(r'^M', 'X',text,flags=re.M)
def ref28():
 t=conv((root/'reference24.cdl').read_text())
 t+='\n.subckt REF28 A B CI S CO VDD VSS\nXFA A B CI CON SN VDD VSS FAxp33_ASAP7_6t_R\nXIS S SN VDD VDD pmos_rvt l=20n nfin=2\nXIN S SN VSS VSS nmos_rvt l=20n nfin=2\nXCS CO CON VDD VDD pmos_rvt l=20n nfin=2\nXCN CO CON VSS VSS nmos_rvt l=20n nfin=2\n.ends REF28\n'
 return t,'REF28'
if label=='ref28': local,sub=ref28()
elif label=='ref16': local=conv((root/'reference16.cdl').read_text());sub='FA16_PTL_12T_R'
else: sub=label;local=(root/(label+'.sp')).read_text()
local=re.sub(r'([np]mos)_(rvt|lvt)',lambda m:m[1]+'_'+vt,local,flags=re.I)
# driver model matches all DUT VT variants physically in transistor count
# For identical pre-input source loads use same RVT driver regardless of DUT VT.
local+='\n.subckt DRV_INV A Y VDD VSS\nXN Y A VSS VSS nmos_rvt l=20n nfin=2\nXP Y A VDD VDD pmos_rvt l=20n nfin=2\n.ends DRV_INV\n'
circuit=f'XDUT a b ci s co vdd 0 {sub}\n'
for i,k in enumerate(('a','b','ci')):
 if buffered:
    circuit+=f'XD{i}a e{k} n{k} vdrv 0 DRV_INV\nXD{i}b n{k} {k} vdrv 0 DRV_INV\n'
def pwl(k):
 pts=[(0.,seq[0][k]*VDD)];prev=seq[0][k]*VDD
 for i,x in enumerate(seq[1:],1):
  now=x[k]*VDD
  if now!=prev:pts.extend([(1000+period*i,prev),(1000+period*i+ramp,now)]);prev=now
 pts.append((1000+len(seq)*period,prev))
 return ' '.join(f'{t:g}p {v:g}' for t,v in pts)
stem=f'{label}-{vt}-{corner}-{loadtxt}fF-euler-uic'+('-buffered' if buffered else '-ideal')
incfile=sim/f'{stem}.inc'; incfile.write_text(local)
data=sim/f'{stem}.dat';deck=sim/f'{stem}.sp';log=sim/f'{stem}.log'
pre='e' if buffered else ''
vals='v(ea) v(eb) v(eci)' if buffered else 'v(a) v(b) v(ci)'
extra=' i(vd) v(a) v(b) v(ci)' if buffered else ''
vd='VD vdrv 0 PWL(0 0 200p '+str(VDD)+' 1n '+str(VDD)+')\n' if buffered else ''
deck.write_text(f"""* same conditions as EXP007 except schematic only, no RC
.lib {lib} {corner}
.include {incfile}
.temp 25
VDD vdd 0 PWL(0 0 200p {VDD} 1n {VDD})
{vd}VA {pre}a 0 PWL({pwl(0)})
VB {pre}b 0 PWL({pwl(1)})
VC {pre}ci 0 PWL({pwl(2)})
{circuit}
CS s 0 {load}
CC co 0 {load}
.options reltol=1e-4 method=gear rshunt=1e12
.control
set wr_vecnames
set wr_singlescale
tran 1p {1000+len(seq)*period}p uic
wrdata {data} {vals} v(s) v(co) i(vdd) i(va) i(vb) i(vc){extra}
quit
.endc
.end
""")
with log.open('w') as f:p=subprocess.run([str(exe),'-b',str(deck)],cwd=sim,stdout=f,stderr=subprocess.STDOUT)
if p.returncode or not data.exists(): raise RuntimeError(f'{stem}: {log.read_text()[-1200:]}')
arr=np.loadtxt(data,skiprows=1);t=arr[:,0]*1e12-1000
if t[-1] < len(seq)*period-1:raise RuntimeError('truncated sim '+stem)
def expected(v):
 a,b,ci=v
 if label.endswith('_10'):ci=1-ci
 return [(a+b+ci)%2,int(a+b+ci>=2)^(label.endswith('_01'))]
fail=[]; delays=[]; dyn=[]; gl=[]; single=[]
def cross_last(t,y,level,v):
 k=np.where((y[:-1]<level)&(y[1:]>=level) if v else (y[:-1]>level)&(y[1:]<=level))[0]
 if not len(k):return None
 k=k[-1];return t[k]+(level-y[k])*(t[k+1]-t[k])/(y[k+1]-y[k])
for i,word in enumerate(seq):
 idx=np.argmin(abs(t-((i+1)*period-20))); actual=arr[idx,4:6]; exp=expected(word)
 if any((x<.9*VDD if e else x>.1*VDD) for x,e in zip(actual,exp)):fail.append([i,word,actual.tolist(),exp])
for i,a,b in transitions:
 start=i*period; end=(i+1)*period-20; m=(t>=start)&(t<=end); x=t[m];y=arr[m,4:6]
 one=sum(u!=v for u,v in zip(a,b))==1
 for j,(u,v) in enumerate(zip(expected(a),expected(b))):
  if u==v:
   excursion=(max(y[:,j]) if not v else VDD-min(y[:,j]))/VDD
   if excursion>.5:gl.append([a,b,['S','CO'][j],float(excursion)])
   continue
  hit=cross_last(x,y[:,j],.5*VDD,v)
  if hit is None:fail.append(['no threshold cross',a,b,j]);continue
  sl1=cross_last(x,y[:,j],(.1 if v else .9)*VDD,v);sl2=cross_last(x,y[:,j],(.9 if v else .1)*VDD,v)
  delays.append({'from':a,'to':b,'out':['S','CO'][j],'delay_ps':float(hit-start-ramp/2),'slew_ps':float(sl2-sl1) if sl1 is not None and sl2 is not None else None,'single_input':one})
 i0=np.argmin(abs(t-start));i1=np.argmin(abs(t-(i+1)*period));bb=arr[i0:i1+1]
 pwr=-VDD*bb[:,6];inp=-np.sum(bb[:,1:4]*bb[:,7:10],axis=1)
 if buffered:inp-=VDD*bb[:,10]
 d=[float(np.trapezoid(q,bb[:,0])*1e15) for q in (pwr,inp,pwr+inp)]
 dyn.append(d)
 if one:single.append(d)
def dm(arcs):
 return {'max_ps':max([d['delay_ps'] for d in arcs],default=None),'avg_ps':float(np.mean([d['delay_ps'] for d in arcs])) if arcs else None,'max_slew_ps':max([d['slew_ps'] for d in arcs if d['slew_ps'] is not None],default=None)}
ans={'label':label,'vt':vt,'corner':corner,'buffered':buffered,'vdd_V':VDD,'load_fF':float(loadtxt),'slew_10_90_ps':20.,'interval_ps':period,'checked_samples':len(seq),'failures':fail,'output_delay_arcs':len(delays),'S':dm([d for d in delays if d['out']=='S']),'CO':dm([d for d in delays if d['out']=='CO']),'all':dm(delays),'single_input':dm([d for d in delays if d['single_input']]),'mean_energy_vdd_input_total_fJ':np.mean(dyn,axis=0).tolist(),'single_input_mean_energy_vdd_input_total_fJ':np.mean(single,axis=0).tolist(),'glitches_gt_halfvdd':gl,'delays':delays}
(out/f'{stem}.json').write_text(json.dumps(ans,indent=2))
print(stem,'fail',len(fail),'delay',ans['all'],'energy',ans['mean_energy_vdd_input_total_fJ'],'glitches',len(gl),flush=True)
