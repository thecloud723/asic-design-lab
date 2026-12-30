from pathlib import Path
import os,sys,subprocess,json,csv,hashlib
import numpy as np
from pathlib import Path
import os,re
ROOT=Path(__file__).resolve().parent
SRC=Path(os.environ['EXP009_POST']).resolve()
PEXD=ROOT/'pex'
PEXD.mkdir(exist_ok=True)
names={}
def load_local(path,rename=None):
    txt=Path(path).read_text()
    lines=txt.splitlines(); ix=next(i for i,l in enumerate(lines) if l.upper().startswith('.SUBCKT ')); sub=lines[ix].split(); ix+=1
    while lines[ix].startswith('+'):
        sub.extend(lines[ix][1:].split()); ix+=1
    name=sub[1]; pins=sub[2:]
    txt=re.sub(r'\\\$(\d+)',r'n_internal_\1',txt); txt=re.sub(r'(?<!\w)\$(\d+)',r'n_internal_\1',txt)
    if rename:txt=txt.replace(name,rename);name=rename
    names[name]=(pins,txt)
    return name
drv=load_local(ROOT/'inputs/driver_pex.sp','DRIVER_INV')
trees={n:load_local(ROOT/(n+'_TREE8-pex.sp')) for n in ('R16','I24')}
def inst(tag,name,pinmap,supply='vdd'):
    default={'VDD':supply,'VSS':'0','VSUB':'0','VWELL':supply}; default.update(pinmap)
    return 'X'+tag+' '+' '.join(default[p.upper()] for p in names[name][0])+' '+name
def crossings(x,y,level):
 idx=np.flatnonzero((y[:-1]<level)&(y[1:]>=level) | (y[:-1]>level)&(y[1:]<=level))
 return [(float(x[k]+(level-y[k])*(x[k+1]-x[k])/(y[k+1]-y[k])),bool(y[k+1]>y[k])) for k in idx]
def cross_last(x,y,level,up):
 vals=[t for t,d in crossings(x,y,level) if d==bool(up)]
 return vals[-1] if vals else None


VDD=.7;period=400.;ramp=25.
inputs=[f'{n}{i}' for i in range(4) for n in 'abcd'];outs=[f'u{i}' for i in range(5)]+[f'v{i}' for i in range(1,5)]
# Vector schedule stored as 16bit words in seq8.json; packed order a0,b0,c0,d0,a1,... 
seq=json.loads((ROOT/'seq8.json').read_text())
def golden(w):
 x=[(w>>j)&1 for j in range(16)]
 a,b,c,d=[x[j::4] for j in range(4)]
 m=[a[i]^b[i]^c[i] for i in range(4)];k=[0]+[int(a[i]+b[i]+c[i]>=2) for i in range(4)]
 u=[m[i]^k[i]^d[i] for i in range(4)]+[k[4]];v=[int(m[i]+k[i]+d[i]>=2) for i in range(4)]
 assert sum(q<<i for i,q in enumerate(u))+sum(q<<(i+1) for i,q in enumerate(v))==sum(sum(q<<i for i,q in enumerate(y)) for y in (a,b,c,d))
 return u+v
for w in range(65536):golden(w)
def generate(label):
 l=[]; ninv=0 if label=='R16' else 5
 for n in inputs:l.extend([inst('d'+n+'a',drv,{'A':'ext'+n,'Y':'n'+n},'vdrv'),inst('d'+n+'b',drv,{'A':'n'+n,'Y':n},'vdrv')])
 p={n.upper():n for n in inputs+outs}
 l.append(inst('tree',trees[label],p))
 return l,ninv

def pwl(k):
 pts=[(0,((seq[0]>>k)&1)*VDD)];prev=pts[0][1]
 for i,w in enumerate(seq[1:],1):
  now=((w>>k)&1)*VDD
  if now!=prev:pts.extend([(period*i,prev),(period*i+ramp,now)]);prev=now
 pts.append((len(seq)*period,prev))
 return ' '.join(f'{t:g}p {v:g}' for t,v in pts)

def run(label,corner='tt',load=1.,step=.5):
 exe=SRC/'env/usrroot/usr/bin/ngspice';lib=SRC/'env/pdk/libs.tech/ngspice/models/asap7.lib';osdi=SRC/'env/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi'
 wd=ROOT/'tree8_runs'/f'{label}_{corner}_{load:g}fF_step{step:g}';wd.mkdir(parents=True,exist_ok=True)
 (wd/'.spiceinit').write_text(f'osdi {osdi}\n');l,ninv=generate(label)
 used=[drv,trees[label]]
 (wd/'cellpex.inc').write_text('\n'.join(names[x][1] for x in used)+'\n')
 text=f'* EXP018 routed 8FA two-level exact compressor (full tree PEX)\n.lib {lib} {corner}\n.include cellpex.inc\n.temp 25\nVDD vdd 0 PWL(0p 0 100p 0.7)\nVDRV vdrv 0 PWL(0p 0 100p 0.7)\n'
 text+='\n'.join(f'VE{n} ext{n} 0 PWL({pwl(k)})' for k,n in enumerate(inputs))+'\n'+'\n'.join(l)+'\n'+'\n'.join(f'CLOAD{n} {n} 0 {load:g}f' for n in outs)+'\n'
 vecs=[f'v(ext{n})' for n in inputs]+[f'v({n})' for n in inputs]+[f'v({n})' for n in outs]+['i(vdd)','i(vdrv)']+[f'i(VE{n})' for n in inputs]
 text+=f'.options reltol=1e-4 method=gear rshunt=1e12 itl4=100\n.control\nset num_threads=1\nset wr_vecnames\nset wr_singlescale\ntran 0.5p {len(seq)*period:g}p 0 {step:g}p uic\nwrdata wave.dat '+' '.join(vecs)+'\nquit\n.endc\n.end\n'
 (wd/'circuit.sp').write_text(text)
 with (wd/'ngspice.log').open('w') as f:p=subprocess.run([str(exe),'-b','circuit.sp'],cwd=wd,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode or not (wd/'wave.dat').exists():raise RuntimeError((wd/'ngspice.log').read_text()[-300:])
 A=np.loadtxt(wd/'wave.dat',skiprows=1);t=A[:,0]*1e12
 if t[-1]<len(seq)*period-.1:raise RuntimeError(f'{label} truncated {t[-1]}ps, expected {len(seq)*period}')
 ev=A[:,1:17];av=A[:,17:33];yv=A[:,33:42];pc=-VDD*A[:,42];pd=-VDD*A[:,43]-np.sum(ev*A[:,44:60],axis=1)
 errors=[];arcs=[];glitches=[];energies=[];rows=[]
 for i,w in enumerate(seq):
  idx=int(np.argmin(abs(t-((i+1)*period-25))));g=golden(w)
  for j,(v,e) in enumerate(zip(yv[idx],g)):
   if v<.9*VDD if e else v>.1*VDD:errors.append([i,w,outs[j],float(v),e])
  if i==0:continue
  prev=seq[i-1];g0=golden(prev);start=i*period;end=(i+1)*period;m=(t>=start)&(t<=end-25);xx=t[m];yy=yv[m];dd=[]
  nst=0;ndyn=0
  for j,(a,b) in enumerate(zip(g0,g)):
   z=yy[:,j];cross=crossings(xx,z,.5*VDD)
   if a==b:
    ex=(max(z) if a==0 else VDD-min(z))/VDD
    if ex>.5:glitches.append({'from':prev,'to':w,'out':outs[j],'kind':'static-output','excursion':float(ex)});nst+=1
    continue
   hit=cross_last(xx,z,.5*VDD,b)
   if hit is None:errors.append([i,w,outs[j],'missing crossing']);continue
   sl1=cross_last(xx,z,(.1 if b else .9)*VDD,b);sl2=cross_last(xx,z,(.9 if b else .1)*VDD,b)
   slew=sl2-sl1 if sl1 is not None and sl2 is not None else None;delay=hit-start-ramp/2;dd.append(delay)
   arcs.append({'from':prev,'to':w,'out':outs[j],'delay_ps':float(delay),'slew_ps':float(slew) if slew is not None else None,'crossings':len(cross)})
   if len(cross)>1:glitches.append({'from':prev,'to':w,'out':outs[j],'kind':'dynamic-output','crossings':len(cross)});ndyn+=1
  win=np.concatenate(([start],t[(t>start)&(t<end)],[end]));comps=[float(np.trapezoid(np.interp(win,t,pwr),win)*1e3) for pwr in (pc,pd,pc+pd)];energies.append(comps)
  rows.append({'i':i,'from':prev,'to':w,'core_fJ':comps[0],'driver_and_input_fJ':comps[1],'total_fJ':comps[2],'worst_delay_ps':max(dd) if dd else None,'static_glitch':nst,'dynamic_glitch':ndyn})
 area=8*.23328 if label=='R16' else 8*.20412+ninv*.04374
 E=np.mean(energies,axis=0).tolist();summary={'topology':'two-level four 4-bit operand compressor; 8 FAs; U+V=A+B+C+D','label':label,'corner':corner,'load_fF':load,'interval_ps':period,'input_slew_ps_10_90':20,'maxstep_ps':step,'vector_count':len(seq),'transition_count':len(seq)-1,'verified_stable_outputs':len(seq)*9,'failures':errors,'logic_exhaustive_vectors':65536,'output_delay_arcs':len(arcs),'fa_count':8,'restoration_inv_count':ninv,'nominal_area_um2_excl_input_drivers':area,'mean_energy_core_drv_total_fJ':E,'effective_power_uW':E[2]*1000/period,'max_delay_ps':max(a['delay_ps'] for a in arcs),'p95_delay_ps':float(np.quantile([x['delay_ps'] for x in arcs],.95)),'max_slew_ps':max(a['slew_ps'] for a in arcs if a['slew_ps'] is not None),'static_glitches':sum(g['kind']=='static-output' for g in glitches),'dynamic_glitches':sum(g['kind']=='dynamic-output' for g in glitches),'glitches':glitches,'arcs':arcs,'solver':'ngspice Gear/rshunt=1e12, 100ps supply ramp with UIC, first interval excluded','input_words':seq,'source_pex_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in PEXD.glob('*.sp')}}
 (wd/'summary.json').write_text(json.dumps(summary,indent=2))
 with (wd/'transitions.csv').open('w') as f:dw=csv.DictWriter(f,fieldnames=rows[0]);dw.writeheader();dw.writerows(rows)
 m=(t>=period-20)&(t<=period+320);wave=np.column_stack([t[m]-period,ev[m],av[m],yv[m],pc[m],pd[m]])
 np.savetxt(wd/'example_wave.csv',wave,delimiter=',',comments='',header='time_ps,'+','.join('external'+n for n in inputs)+','+','.join(inputs)+','+','.join(outs)+',core_W,driver_W')
 (wd/'wave.dat').unlink()
 print(label,'check',summary['verified_stable_outputs'],'errors',len(errors),'delay',summary['max_delay_ps'],'slew',summary['max_slew_ps'],'energy',E,'glitch',summary['static_glitches'],summary['dynamic_glitches'],flush=True)
if __name__=='__main__':run(sys.argv[1],*(sys.argv[2:3] or ['tt']),float(sys.argv[3]) if len(sys.argv)>3 else 1.,float(sys.argv[4]) if len(sys.argv)>4 else .5)

