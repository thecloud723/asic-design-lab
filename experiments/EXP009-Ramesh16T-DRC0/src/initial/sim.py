from pathlib import Path
import argparse,itertools, subprocess, numpy as np,json,re
R=Path(__file__).resolve().parent; E=R.parent/'simenv'; NG=E/'usrroot/usr/bin/ngspice'; LIB=E/'pdk/libs.tech/ngspice/models/asap7.lib'; OSDI=E/'pdk/libs.tech/ngspice/osdi/bsimcmg.osdi'
states=list(itertools.product([0,1],repeat=3)); transitions=[(a,b) for a in states for b in states if a!=b]
seq=[x for pair in transitions for x in pair]
PER=300;RAMP=25
def convert(txt):
 return '\n'.join('X'+re.sub(r'\s+w=\S+','',l[1:],flags=re.I) if re.match(r'^M\S+\s',l,re.I) else l for l in txt.splitlines())+'\n'
def cross(t,y,lev,direction):
 m=(y[:-1]<lev)&(y[1:]>=lev) if direction else (y[:-1]>lev)&(y[1:]<=lev)
 k=np.nonzero(m)[0]
 if not k.size:return None
 k=k[-1];return float(t[k]+(lev-y[k])*(t[k+1]-t[k])/(y[k+1]-y[k]))
def expected(a):return [sum(a)%2,int(sum(a)>=2)]
def test(name,corner,vdd,load,buffered,temp=25):
 cdls={'ramesh':'fa16_2026_ramesh.cdl','old16':'fa16_1992.cdl','std28':'fa24_6t_library.cdl'}
 subckt={'ramesh':'FA16_RAMESH_2026','old16':'FA16_PTL_12T_R','std28':'FAxp33_ASAP7_6t_R'}
 suf=f'{name}-{corner}-{vdd:g}V-{load:g}fF-{temp}C-{"buf" if buffered else "ideal"}'
 work=R/'run'/suf;work.mkdir(parents=True,exist_ok=True);(work/'.spiceinit').write_text(f'osdi {OSDI}\n')
 circuit=convert((R/cdls[name]).read_text())+convert((R/'inverter_2fin.cdl').read_text())
 # fixed and mapped body rails. Same Fin count for all transistors; not exact paper transistor sizing.
 external=('ea','eb','eci') if buffered else ('a','b','ci')
 def pwl(k):
  pts=[(0,seq[0][k]*vdd)];prev=seq[0][k]
  for i,x in enumerate(seq[1:],1):
   if x[k]!=prev:
    pts += [(PER*i,prev*vdd),(PER*i+RAMP,x[k]*vdd)];prev=x[k]
  pts += [(len(seq)*PER,prev*vdd)]
  return ' '.join(f'{t:g}p {v:g}' for t,v in pts)
 deck=f'''* common pre-layout testbench {suf}
.lib {LIB} {corner}
{circuit}
.temp {temp}
VDD vdd 0 {vdd}
VD drv 0 {vdd}
'''
 for k,(n,src) in enumerate(zip(external,['VA','VB','VC'])):deck+=f'{src} {n} 0 PWL({pwl(k)})\n'
 if buffered:
  for x,y in zip(external,('a','b','ci')):
   deck+=f'X{x}i1 {x} n{x} drv 0 INV2F\nX{x}i2 n{x} {y} drv 0 INV2F\n'
 if name=='std28':
  deck+=f'XFA a b ci con sn vdd 0 {subckt[name]}\nXIS sn s vdd 0 INV2F\nXIC con co vdd 0 INV2F\n'
 else:deck+=f'XFA a b ci s co vdd 0 {subckt[name]}\n'
 deck+=f'CS s 0 {load}f\nCC co 0 {load}f\n.options reltol=1e-4\n.control\nset wr_vecnames\nset wr_singlescale\ntran 0.5p {len(seq)*PER}p\nwrdata data.dat '
 deck+=' '.join(f'v({n})' for n in external)+' v(a) v(b) v(ci) v(s) v(co) i(vdd) i(vd) i(va) i(vb) i(vc)'
 if name=='ramesh':deck+=' v(xfa.xor) v(xfa.xnor)'
 deck+='\nquit\n.endc\n.end\n'
 (work/'bench.sp').write_text(deck)
 with (work/'ngspice.log').open('w') as f:r=subprocess.run([str(NG),'-b','bench.sp'],cwd=work,stdout=f,stderr=subprocess.STDOUT)
 data=work/'data.dat'
 if r.returncode or not data.exists():raise RuntimeError(f'{suf}: {(work/"ngspice.log").read_text()[-1200:]}')
 a=np.loadtxt(data,skiprows=1);t=a[:,0]*1e12
 if t[-1] < len(seq)*PER-1:raise RuntimeError('truncated '+suf)
 # columns: t; ext A/B/CI; internal A/B/CI; S/CO; Ivd,I drv,I va,I vb,I vc; optional XOR/XNOR
 fail=[];delays=[];dyn=[];gl=[];single=[];dc=[]
 for i,w in enumerate(seq):
  j=np.argmin(abs(t-((i+1)*PER-20)));vol=a[j,7:9];ex=expected(w)
  if any((v<.9*vdd if e else v>.1*vdd) for v,e in zip(vol,ex)):fail.append([i,w,vol.tolist(),ex])
  dc.append({'word':w,'S_CO_V':vol.tolist(),'X_XN_V':a[j,14:16].tolist() if name=='ramesh' else None})
 for k,(x,y) in enumerate(transitions):
  i=2*k+1;start=i*PER;end=(i+1)*PER-20;m=(t>=start)&(t<=end);tt=t[m];vv=a[m,7:9]
  one=sum(z!=w for z,w in zip(x,y))==1
  for j,(u,v) in enumerate(zip(expected(x),expected(y))):
   if u==v:
    excursion=(max(vv[:,j]) if not v else vdd-min(vv[:,j]))/vdd
    if excursion>.5:gl.append([x,y,['S','CO'][j],float(excursion)])
    continue
   hit=cross(tt,vv[:,j],.5*vdd,v)
   if hit is None:fail.append(['no output threshold cross',x,y,j]);continue
   lo=cross(tt,vv[:,j],(.1 if v else .9)*vdd,v);hi=cross(tt,vv[:,j],(.9 if v else .1)*vdd,v)
   delays.append({'from':x,'to':y,'out':['S','CO'][j],'delay_ps':hit-start-RAMP/2,'slew_ps':None if lo is None or hi is None else hi-lo,'single_input':one})
  i0=np.argmin(abs(t-start));i1=np.argmin(abs(t-(i+1)*PER));bb=a[i0:i1+1]
  pwr=-vdd*bb[:,9];pdrv=-vdd*bb[:,10];pin=-np.sum(bb[:,1:4]*bb[:,11:14],axis=1)
  d=[float(np.trapezoid(p,bb[:,0])*1e15) for p in (pwr,pdrv,pin,pwr+pdrv+pin)];dyn.append(d)
  if one:single.append(d)
 def dm(d):
  return {'n':len(d),'max_ps':max((x['delay_ps'] for x in d),default=None),'avg_ps':float(np.mean([x['delay_ps'] for x in d])) if d else None,'max_slew_ps':max((x['slew_ps'] for x in d if x['slew_ps'] is not None),default=None)}
 ans={'name':name,'corner':corner,'vdd':vdd,'load_fF':load,'buffered':buffered,'temperature_C':temp,'transitions':len(transitions),'stable_samples':len(seq),'failures':fail,'all':dm(delays),'S':dm([d for d in delays if d['out']=='S']),'C':dm([d for d in delays if d['out']=='CO']),'single':dm([d for d in delays if d['single_input']]),'energy_VDD_DRV_INPUT_TOTAL_fJ':np.mean(dyn,axis=0).tolist(),'energy_single':np.mean(single,axis=0).tolist(),'glitches_gt_halfvdd':gl,'delays':delays,'dc':dc}
 (R/'results'/f'{suf}.json').write_text(json.dumps(ans,indent=2))
 print(suf,'fail',len(fail),'max',ans['all']['max_ps'],'fJ',ans['energy_VDD_DRV_INPUT_TOTAL_fJ'],'glitches',len(gl),flush=True)
 return ans
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('name',choices=['ramesh','old16','std28']);p.add_argument('--corner',default='tt');p.add_argument('--vdd',type=float,default=.7);p.add_argument('--load',type=float,default=1);p.add_argument('--buffered',action='store_true');p.add_argument('--temp',type=float,default=25);o=p.parse_args();test(o.name,o.corner,o.vdd,o.load,o.buffered,o.temp)
