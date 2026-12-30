from pathlib import Path
import numpy as np,itertools,subprocess,json,sys,re,os
root=Path(__file__).resolve().parent; out=root/'results'; sim=root/'sim'; exe=root/'env/usrroot/usr/bin/ngspice'; lib=root/'env/pdk/libs.tech/ngspice/models/asap7.lib'
label,corner,loadtxt=sys.argv[1:4]; load=float(loadtxt)*1e-15; VDD=.7; period=300.; ramp=25.
states=list(itertools.product([0,1],repeat=3)); edges=list(itertools.product(states,repeat=2)); edges=[(a,b) for a,b in edges if a!=b]
seq=[tuple(map(int,x)) for x in ("000","001","011","010","110","111","101","100","000")]; transitions=[(i,seq[i-1],seq[i]) for i in range(1,len(seq))]
def inc(p):
 text=p.read_text(); sub=next(l.split() for l in text.splitlines() if l.upper().startswith('.SUBCKT ')); name=sub[1]
 text=re.sub(r'\\\$(\d+)',r'n_internal_\1',text); text=re.sub(r'(?<!\w)\$(\d+)',r'n_internal_\1',text)
 return text,name,sub[2:]
def inst(tag,name,pins,mp):
 return f'X{tag} '+ ' '.join(mp[p.upper()] for p in pins)+' '+name+'\n'
mp={'A':'a','B':'b','CI':'ci','CIN':'ci','SN':'s','CON':'co','S':'s','SUM':'s','CO':'co','COUT':'co','VDD':'vdd','VSS':'0','VSUB':'0','VWELL':'vdd'}
if label.startswith('std'):
 prefix=label.removeprefix('std')
 text,fn,fp=inc(out/f'{prefix}_FA/pex.sp'); iti,ivn,ivp=inc(out/f'{prefix}_INV/pex.sp')
 local=text+'\n'+iti
 circuit=inst('FA',fn,fp,mp|{'SN':'sn','CON':'con'})+inst('IS',ivn,ivp,mp|{'A':'sn','Y':'s'})+inst('IC',ivn,ivp,mp|{'A':'con','Y':'co'})
else:
 local,n,pins=inc(out/label/'pex.sp');circuit=inst('FA',n,pins,mp)
# All circuits use the same physical 6T two-inverter input drivers.
drvtext,dn,dp=inc(out/'6t_INV/pex.sp')
drvtext=drvtext.replace(dn,'DRIVER_INV')
local+='\n'+drvtext
for ix,k in enumerate(('a','b','ci')):
 circuit+=inst('D'+str(ix)+'a','DRIVER_INV',dp,mp|{'A':'e'+k,'Y':'n'+k,'VDD':'vdrv','VWELL':'vdrv'})
 circuit+=inst('D'+str(ix)+'b','DRIVER_INV',dp,mp|{'A':'n'+k,'Y':k,'VDD':'vdrv','VWELL':'vdrv'})
stem=f'{label}-{corner}-{loadtxt}fF-buffered-gray8'
incfile=sim/f'{stem}.inc'; incfile.write_text(local)
def pwl(k):
 invert='isscc12t_inv' in label and k in (0,1)
 pts=[(0.,((1-seq[0][k]) if invert else seq[0][k])*VDD)];prev=((1-seq[0][k]) if invert else seq[0][k])*VDD
 for i,x in enumerate(seq[1:],1):
  now=((1-x[k]) if invert else x[k])*VDD
  if now!=prev:pts.extend([(period*i,prev),(period*i+ramp,now)]);prev=now
 pts.append((len(seq)*period,prev))
 return ' '.join(f'{t:g}p {v:g}' for t,v in pts)
data=sim/f'{stem}.dat';deck=sim/f'{stem}.sp';log=root/'logs'/f'{stem}.log'
deck.write_text(f'''* identical stimulus and load, all 56 transitions; fa24 models inverted SN/CON
.lib {lib} {corner}
.include {incfile}
.temp 25
VDD vdd 0 {VDD}
VD vdrv 0 {VDD}
VA ea 0 PWL({pwl(0)})
VB eb 0 PWL({pwl(1)})
VC eci 0 PWL({pwl(2)})
{circuit}
CS s 0 {load}
CC co 0 {load}
.options reltol=1e-4 method=gear rshunt=1e12
.control
set num_threads=1
set wr_vecnames
set wr_singlescale
tran 0.5p {len(seq)*period}p
wrdata {data} v(ea) v(eb) v(eci) v(s) v(co) i(vdd) i(va) i(vb) i(vc) i(vd) v(a) v(b) v(ci)
quit
.endc
.end
''')
with log.open('w') as f:p=subprocess.run([str(exe),'-b',str(deck)],cwd=sim,stdout=f,stderr=subprocess.STDOUT)
if p.returncode or not data.exists(): raise RuntimeError(f'{stem}: {log.read_text()[-1200:]}')
arr=np.loadtxt(data,skiprows=1);t=arr[:,0]*1e12
if t[-1] < len(seq)*period-1:raise RuntimeError('truncated sim '+stem)
def expected(v):
 e=[sum(v)%2,int(sum(v)>=2)]
 return [1-e[0],e[1]] if "restored" in label else ([1-u for u in e] if label.startswith("fa24_") else e)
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
 pwr=-VDD*bb[:,6];inp=-np.sum(bb[:,1:4]*bb[:,7:10],axis=1)-VDD*bb[:,10]
 d=[float(np.trapezoid(q,bb[:,0])*1e15) for q in (pwr,inp,pwr+inp)]
 dyn.append(d)
 if one:single.append(d)
def dm(arcs):
 return {'max_ps':max([d['delay_ps'] for d in arcs],default=None),'avg_ps':float(np.mean([d['delay_ps'] for d in arcs])) if arcs else None,'max_slew_ps':max([d['slew_ps'] for d in arcs if d['slew_ps'] is not None],default=None)}
ans={'label':label,'output_polarity':'inverted' if label.startswith('fa24_') else 'positive','corner':corner,'vdd_V':VDD,'load_fF':float(loadtxt),'slew_10_90_ps':20.,'interval_ps':period,'checked_samples':len(seq),'failures':fail,'output_delay_arcs':len(delays),'S':dm([d for d in delays if d['out']=='S']),'CO':dm([d for d in delays if d['out']=='CO']),'all':dm(delays),'single_input':dm([d for d in delays if d['single_input']]),'mean_energy_vdd_input_total_fJ':np.mean(dyn,axis=0).tolist(),'single_input_mean_energy_vdd_input_total_fJ':np.mean(single,axis=0).tolist(),'glitches_gt_halfvdd':gl,'delays':delays}
(out/f'{stem}.json').write_text(json.dumps(ans,indent=2))
print(stem,'fail',len(fail),'delay',ans['all'],'energy',ans['mean_energy_vdd_input_total_fJ'],'glitches',len(gl),flush=True)
