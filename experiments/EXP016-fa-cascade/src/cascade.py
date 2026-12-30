from pathlib import Path
import itertools,random,re,subprocess,sys,json,os,statistics,argparse,csv,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
SRC=Path(os.environ['EXP009_POST']).resolve()
PEXD=ROOT/'pex'; PEXD.mkdir(exist_ok=True)
VDD=.7; PERIOD=float(os.environ.get("PERIOD_PS","600")); RAMP=25.; N=4
inputs=[f'{ch}{i}' for ch in 'abcd' for i in range(N)]
outputs=[f'u{i}' for i in range(N+1)]+[f'v{i}' for i in range(1,N+1)]
random_seed=72316

def bits(word):return [(word>>i)&1 for i in range(16)]
def golden(word):
 a,b,c,d=[(word>>(k*N))&15 for k in range(4)]
 s=a^b^c; t=((a&b)|(a&c)|(b&c))<<1
 u=(s^(t&15)^d)|(t&16)
 v=((s&(t&15))|(s&d)|((t&15)&d))<<1
 assert u+v==a+b+c+d
 return [(u>>i)&1 for i in range(5)]+[(v>>i)&1 for i in range(1,5)]

def altern_check(word):
 x=bits(word);a,b,c,d=[x[4*k:4*k+4] for k in range(4)]
 sn=[1-(a[i]^b[i]^c[i]) for i in range(4)]
 cn=[1]+[1-int(a[i]+b[i]+c[i]>=2) for i in range(4)]
 db=[1-z for z in d]
 u=[1-(sn[i]^cn[i]^db[i]) for i in range(4)]+[1-cn[4]]
 v=[1-int(sn[i]+cn[i]+db[i]>=2) for i in range(4)]
 return u+v
assert all(altern_check(word)==golden(word) for word in range(1<<16))
# Corner cases, carries from first and second levels, 16 exact single-input transitions then random multi-input patterns.
seq=[0,0xffff,0,0xaaaa,0x5555,0xf0f0,0x0f0f,0x3333,0xcccc,0xff00,0x00ff,0x9999,0x6666,0x8421,0x1248,0x7fff,0x8000,0xffff,0x0000]
for i in range(16):seq.append(seq[-1]^(1<<i))
rng=random.Random(random_seed)
for i in range(int(os.environ.get("RANDOM_VECTORS","45"))):
 w=rng.randrange(65536)
 if w==seq[-1]:w^=1
 seq.append(w)

if os.environ.get("QUICK"):
 seq=[0,0xffff,0,0xaaaa,0x5555,0xff00,0x00ff,0x2222,0x4444,0x8888,0x8889,0x8881,0x8081,0x0081,0xabcd,0x1357]
assert not any(a==b for a,b in zip(seq,seq[1:]))

names={}
def loadpex(rel,file,rename=None):
 source=SRC/'results'/rel/'pex.sp'
 dest=PEXD/file
 if not dest.exists():dest.write_bytes(source.read_bytes())
 text=dest.read_text(); sub=next(l.split() for l in text.splitlines() if l.upper().startswith('.SUBCKT ')); name=sub[1]; pins=sub[2:]
 text=re.sub(r'\\\$(\d+)',r'n_internal_\1',text);text=re.sub(r'(?<!\w)\$(\d+)',r'n_internal_\1',text)
 if rename:text=text.replace(name,rename);name=rename
 names[name]=(pins,text)
 return name
fa16=loadpex('fa16_fixed','fa16_fixed.sp')
fa24=loadpex('75t_FA','fa24_75t.sp')
inv75=loadpex('75t_INV','inv75.sp')
drv=loadpex('6t_INV','inv6t_driver.sp','DRIVER_INV')

def inst(tag,name,pinmap,supply='vdd'):
 default={'VDD':supply,'VSS':'0','VSUB':'0','VWELL':supply}
 default.update(pinmap)
 return 'X'+tag+' '+' '.join(default[p.upper()] for p in names[name][0])+' '+name

def generate(label,wireR,wireC):
 lines=[]; fa_count=inv_count=0
 def f(tag,a,b,c,s,co):
  nonlocal fa_count,inv_count
  fa_count+=1
  if label=='R16':lines.append(inst(tag,fa16,{'A':a,'B':b,'CI':c,'S':s,'CO':co}))
  elif label=='P28':
   lines.append(inst(tag,fa24,{'A':a,'B':b,'CI':c,'SN':tag+'sn','CON':tag+'cn'}))
   for i,raw,y in [('s',tag+'sn',s),('c',tag+'cn',co)]:lines.append(inst(tag+'i'+i,inv75,{'A':raw,'Y':y}));inv_count+=1
  else:lines.append(inst(tag,fa24,{'A':a,'B':b,'CI':c,'SN':s,'CON':co}))
 # exact equal physical 6T 2x inverters driver chain for all 16 input pins
 for n in inputs:
  lines.append(inst('d'+n+'a',drv,{'A':'e'+n,'Y':'n'+n},'vdrv'))
  lines.append(inst('d'+n+'b',drv,{'A':'n'+n,'Y':n},'vdrv'))
 # Optional illustrative inter-cell wire RC, not layout-extracted.
 # Each Stage1 S/CO is consumed by one Stage2 input (except terminal c4) so one simple pi branch per actual net.
 wires={}
 def conn(net):
  if not wireR and not wireC:return net
  dst=net+'w';wires[net]=dst
  return dst
 for i in range(4):f('l1_'+str(i),f'a{i}',f'b{i}',f'c{i}',f's{i}',f'k{i+1}')
 for i in range(4):
  dd=f'd{i}'
  if label=='I24':
   dd=f'db{i}';lines.append(inst('di'+str(i),inv75,{'A':f'd{i}','Y':dd}));inv_count+=1
  f('l2_'+str(i),conn(f's{i}'),conn(f'k{i}') if i else ('vdd' if label=='I24' else '0'),dd,f'u{i}',f'v{i+1}')
 # pass-through carry bit (stage1 C4) must be restored for native negative-output stage1.
 if label=='I24':lines.append(inst('terminal',inv75,{'A':conn('k4'),'Y':'u4'}));inv_count+=1
 else:
  # zero-ohm wire with one output pin named u4 via V passthrough (measure no supply current for it)
  lines.append(f'Vpass {conn("k4")} u4 0')
 for i,(n,m) in enumerate(wires.items()):
  lines += [f'Rwire{i} {n} {m} {max(wireR,0.001)}',f'Cwire{i}a {n} 0 {wireC/2}f',f'Cwire{i}b {m} 0 {wireC/2}f']
 return lines,fa_count,inv_count

def pwl(k):
 pts=[(0,((seq[0]>>k)&1)*VDD)];prev=pts[0][1]
 for i,w in enumerate(seq[1:],1):
  now=((w>>k)&1)*VDD
  if now!=prev:pts.extend([(PERIOD*i,prev),(PERIOD*i+RAMP,now)]);prev=now
 pts.append((len(seq)*PERIOD,prev))
 return ' '.join(f'{t:g}p {v:g}' for t,v in pts)

def crossings(x,y,level):
 idx=np.flatnonzero((y[:-1]<level)&(y[1:]>=level) | (y[:-1]>level)&(y[1:]<=level))
 return [(float(x[k]+(level-y[k])*(x[k+1]-x[k])/(y[k+1]-y[k])),bool(y[k+1]>y[k])) for k in idx]
def cross_last(x,y,level,up):
 vals=[t for t,d in crossings(x,y,level) if d==bool(up)]
 return vals[-1] if vals else None

def run(label,corner,load,wireR=0,wireC=0):
 exe=SRC/'env/usrroot/usr/bin/ngspice';lib=SRC/'env/pdk/libs.tech/ngspice/models/asap7.lib';osdi=SRC/'env/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi'
 stem=f'{label}_{corner}_{load:g}fF_R{wireR:g}_C{wireC:g}_gear_uic_fast'+('_quick' if os.environ.get('QUICK') else '')+os.environ.get('RUN_SUFFIX','')
 wd=ROOT/'runs'/stem;wd.mkdir(parents=True,exist_ok=True)
 (wd/'.spiceinit').write_text(f'osdi {osdi}\n')
 lines,fa_count,inv_count=generate(label,wireR,wireC)
 # local pre-PEX subcircuit includes combined without modifying original files.
 used=[drv,fa16] if label=='R16' else [drv,fa24,inv75]
 (wd/'cellpex.inc').write_text('\n'.join(names[x][1] for x in used)+'\n')
 data=wd/'wave.dat'; deck=wd/'circuit.sp';log=wd/'ngspice.log'
 text='* EXP016 cell-PEX two-stage 4-input 4-bit carry save compressor tree\n'+f'.lib {lib} {corner}\n.include cellpex.inc\n.temp 25\nVDD vdd 0 PWL(0p 0 100p 0.7)\nVDRV vdrv 0 PWL(0p 0 100p 0.7)\n'
 text+= '\n'.join(f'VE{n} e{n} 0 PWL({pwl(k)})' for k,n in enumerate(inputs))+'\n'
 text+='\n'.join(lines)+'\n'+'\n'.join(f'CLOAD{n} {n} 0 {load:g}f' for n in outputs)+'\n'
 # record voltage input, actual driver out, final outputs and 2 supplies + all source currents
 vecs=[f'v(e{n})' for n in inputs]+[f'v({n})' for n in inputs]+[f'v({n})' for n in outputs]+['i(vdd)','i(vdrv)']+[f'i(VE{n})' for n in inputs]
 text+=f".options reltol=1e-4 method=gear rshunt=1e12 itl4=100\n.control\nset num_threads=1\nset wr_vecnames\nset wr_singlescale\ntran 0.5p {len(seq)*PERIOD:g}p 0 {float(os.environ.get('MAX_STEP_PS','4')):g}p uic\nwrdata wave.dat "+' '.join(vecs)+'\nquit\n.endc\n.end\n'
 deck.write_text(text)
 with log.open('w') as lf:p=subprocess.run([str(exe),'-b','circuit.sp'],cwd=wd,stdout=lf,stderr=subprocess.STDOUT)
 if p.returncode or not data.exists():raise RuntimeError(f'{stem}: {log.read_text()[-1500:]}')
 A=np.loadtxt(data,skiprows=1);t=A[:,0]*1e12
 if t[-1]<len(seq)*PERIOD-0.5:raise RuntimeError(f'truncated {stem} t={t[-1]}')
 ev=A[:,1:17];av=A[:,17:33];yv=A[:,33:42]; pv=-VDD*A[:,42]; pd=-VDD*A[:,43]-np.sum(ev*A[:,44:60],axis=1)
 errors=[]; arcs=[]; glitches=[]; energies=[]; transition_details=[]
 for i,w in enumerate(seq):
  k=int(np.argmin(abs(t-((i+1)*PERIOD-25))));g=golden(w);y=yv[k,:]
  for j,(z,e) in enumerate(zip(y,g)):
   if (z<.9*VDD if e else z>.1*VDD):errors.append({'sample':i,'word':hex(w),'out':outputs[j],'actual':float(z),'expected':e})
  if not i:continue
  prev=seq[i-1];g0=golden(prev);start=i*PERIOD;end=(i+1)*PERIOD
  m=(t>=start)&(t<=end-25);xx=t[m];yy=yv[m,:]
  ep=[];max_delay=None;switches=0;rawgl=0
  for j,(a,b) in enumerate(zip(g0,g)):
   z=yy[:,j];cross=crossings(xx,z,.5*VDD)
   if a==b:
    ex=(max(z) if a==0 else VDD-min(z))/VDD
    if ex>.5:glitches.append({'from':hex(prev),'to':hex(w),'out':outputs[j],'kind':'static-output','excursion':float(ex),'crossings':len(cross)});rawgl+=1
    continue
   hit=cross_last(xx,z,.5*VDD,b)
   if hit is None:errors.append({'sample':i,'out':outputs[j],'fault':'no threshold crossing'});continue
   sl1=cross_last(xx,z,(.1 if b else .9)*VDD,b);sl2=cross_last(xx,z,(.9 if b else .1)*VDD,b)
   slew=sl2-sl1 if sl1 is not None and sl2 is not None else None
   delay=hit-start-RAMP/2
   arcs.append({'from':hex(prev),'to':hex(w),'out':outputs[j],'delay_ps':float(delay),'slew_ps':float(slew) if slew is not None else None,'crossings':len(cross)})
   if len(cross)>1:glitches.append({'from':hex(prev),'to':hex(w),'out':outputs[j],'kind':'dynamic-output','crossings':len(cross)});rawgl+=1
   max_delay=max(delay,max_delay if max_delay is not None else float('-inf'));switches+=1
  # precise window integration including boundary interpolation on adaptive sample grid.
  idx=np.flatnonzero((t>start)&(t<end));win=np.concatenate(([start],t[idx],[end]));comp=[]
  for pwr in (pv,pd,pv+pd):comp.append(float(np.trapezoid(np.interp(win,t,pwr),win)*1e3)) # W*ps -> fJ
  energies.append(comp);transition_details.append({'index':i,'from':hex(prev),'to':hex(w),'fa_energy_fJ':comp[0],'driver_input_energy_fJ':comp[1],'total_energy_fJ':comp[2],'delay_ps':max_delay,'switching_outputs':switches,'glitches':rawgl,'input_hamming':(w^prev).bit_count()})
 # Select one same fixed waveform window for all variants: input transition all zeros to all ones.
 m=(t>=PERIOD-20)&(t<=PERIOD+350)
 waveform=np.column_stack([t[m]-PERIOD,ev[m,0],av[m,0],yv[m,:],pv[m],pd[m]])
 np.savetxt(wd/'example_wave.csv',waveform,delimiter=',',header='time_ps,eA0,A0,'+','.join(outputs)+',core_VDD_W,input_drv_W',comments='')
 # record per-vector energy and max delay for each variant (reproducible plotting).
 with (wd/'transitions.csv').open('w') as f:
  cw=csv.DictWriter(f,fieldnames=transition_details[0]);cw.writeheader();cw.writerows(transition_details)
 area=8*.23328 if label=='R16' else 8*.20412+inv_count*.04374
 summary={'label':label,'corner':corner,'load_fF':load,'wire_R_ohm_per_stage1_link':wireR,'wire_C_fF_per_stage1_link':wireC,'solver':f'gear+rshunt1e12, UIC supply ramp 0..100ps (first window discarded), 0.5ps tstep/{os.environ.get("MAX_STEP_PS","4")}ps tmax adaptive','period_ps':PERIOD,'input_10_90_slew_ps':20,'random_seed':random_seed,'vector_count':len(seq),'transition_count':len(seq)-1,'static_checks':len(seq)*len(outputs),'output_arcs':len(arcs),'single_input_vectors':sum(x['input_hamming']==1 for x in transition_details),'topology_exhaustive_count':65536,'fa_count':fa_count,'restoration_inv_count':inv_count,'nominal_cell_area_um2_excl_input_drivers':area,'pos_output':True,'failed_checks':errors,'delay_max_ps':max(x['delay_ps'] for x in arcs),'delay_p95_ps':float(np.quantile([x['delay_ps'] for x in arcs],.95)),'slew_max_ps':max(x['slew_ps'] for x in arcs if x['slew_ps'] is not None),'energy_mean_core_drv_total_fJ':np.mean(energies,axis=0).tolist(),'effective_mean_power_uW':float(np.mean(energies,axis=0)[2]/PERIOD*1000),'glitches_static':sum(x['kind']=='static-output' for x in glitches),'glitches_dynamic':sum(x['kind']=='dynamic-output' for x in glitches),'arc_details':arcs,'glitches':glitches,'source_pex_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in PEXD.glob('*.sp')}}
 (wd/'summary.json').write_text(json.dumps(summary,indent=2))
 (wd/'wave.dat').unlink() # large raw trace can be regenerated from identical deck/inputs; example waveform + all arc table retained
 print(stem,'checks',summary['static_checks'],'errors',len(errors),'delay',summary['delay_max_ps'],'slew',summary['slew_max_ps'],'energy',summary['energy_mean_core_drv_total_fJ'],'glitches',summary['glitches_static'],summary['glitches_dynamic'],flush=True)
 return summary

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('label',choices=['R16','P28','I24']);p.add_argument('corner',choices=['tt','ff','ss']);p.add_argument('load',type=float);p.add_argument('--wire-r',type=float,default=0);p.add_argument('--wire-c',type=float,default=0);a=p.parse_args()
 (ROOT/('vectors_quick.json' if os.environ.get('QUICK') else 'vectors.json')).write_text(json.dumps([{'word':hex(w),'operands':[(w>>i*4)&15 for i in range(4)],'outputs':golden(w)} for w in seq],indent=2))
 run(a.label,a.corner,a.load,a.wire_r,a.wire_c)
