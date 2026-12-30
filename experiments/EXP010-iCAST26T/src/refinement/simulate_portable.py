"""Actual transistor-level ASAP7 pre-layout trial. Matched physical input drivers and S/C load.
56 transitions, 8 words. Direct pin voltages vs actual drive chain, FO4 optional.
Outputs: detailed arcs, stable samples, glitch count, energy of VDD and drivers.
"""
from pathlib import Path
import sys,itertools,subprocess,json,re,os,numpy as np
R=Path(__file__).resolve().parent; M=Path(os.environ['SIMENV_DIR']).resolve();sim=R/'sim';sim.mkdir(exist_ok=True)
(sim/'.spiceinit').write_text('osdi '+str(M/'pdk/libs.tech/ngspice/osdi/bsimcmg.osdi')+'\n')
label=sys.argv[1];corner=sys.argv[2];vdd=float(sys.argv[3]);mode=sys.argv[4] # ideal/driver/fo4
load=float(sys.argv[5]) if len(sys.argv)>5 else 1
period=150. if vdd>=.6 else 2000.;ramp=25.
states=list(itertools.product([0,1],repeat=3));adj={a:[b for b in reversed(states)if a!=b] for a in states}
stack=[states[0]];tour=[]
while stack:
 a=stack[-1]
 if adj[a]:stack.append(adj[a].pop())
 else:tour.append(stack.pop())
seq=list(reversed(tour));edges=list(zip(seq,seq[1:]))
assert len(edges)==56 and len(set(edges))==56

outname=f'{label}-{corner}-{vdd:g}V-{mode}-{load:g}fF-euler'
def pwl(k):
 pts=[(0,seq[0][k]*vdd)];prev=pts[0][1]
 for i,x in enumerate(seq[1:],1):
  now=x[k]*vdd
  if now!=prev:pts.extend([(period*i,prev),(period*i+ramp,now)]);prev=now
 pts.append((len(seq)*period,prev))
 return ' '.join(f'{t:g}p {v:g}' for t,v in pts)
src=R/(label+'.sp')
if not src.exists():raise Exception(src)
subline=next(l.split() for l in src.read_text().splitlines()if l.lower().startswith('.subckt'));sub=subline[1]; pins=subline[2:]
pinmap={'A':'a','B':'b','CI':'ci','S':'s','CO':'co','VDD':'vdd','VSS':'0','VSUB':'0','VWELL':'vdd','SN':'s','CON':'co'}

# I/O model each INV uses identical 2fin RVT devices. Drivers & loads have separate measured supplies.
circ=[]
for i,n in enumerate(('a','b','ci')):
 ex='e'+n if mode!='ideal' else n
 circ.append(f'V{n} {ex} 0 PWL({pwl(i)})')
 if mode!='ideal': circ.extend((f'XD{i}a {ex} n{n} vdrv 0 INV',f'XD{i}b n{n} {n} vdrv 0 INV'))
circ.append('XFA '+ ' '.join(pinmap[k.upper()]for k in pins)+' '+sub)
for n in ['s','co']:
 if mode=='fo4':
  circ.extend(f'XL{n}{i} {n} load{n}{i} vload 0 INV' for i in range(4))
 else:circ.append(f'C{n} {n} 0 {load:f}f')
deck=sim/(outname+'.sp');data=sim/(outname+'.dat');log=sim/(outname+'.log')
deck.write_text(f"""* {outname} independent pre-layout adapted to public ASAP7
.lib {M/'pdk/libs.tech/ngspice/models/asap7.lib'} {corner}
.include {src}
.temp 25
VDD vdd 0 {vdd}
VD vdrv 0 {vdd}
VL vload 0 {vdd}
.subckt INV A Y VP VN
XP Y A VP VP pmos_rvt l=20n nfin=2
XN Y A VN VN nmos_rvt l=20n nfin=2
.ends INV
{chr(10).join(circ)}
.options reltol=1e-3 method=gear rshunt=1e12 cshunt=1e-18
.control
set wr_vecnames
set wr_singlescale
tran 2p {len(seq)*period:g}p
wrdata {data} v(a) v(b) v(ci) v(s) v(co) i(vdd) i(va) i(vb) i(vci) i(vd) i(vl)
quit
.endc
.end
""")
with log.open('w')as f:p=subprocess.run([str(M/'usrroot/usr/bin/ngspice'),'-b',str(deck)],cwd=sim,stdout=f,stderr=subprocess.STDOUT)
if p.returncode or not data.exists():raise RuntimeError(log.read_text()[-1000:])
ar=np.loadtxt(data,skiprows=1);t=ar[:,0]*1e12
if t[-1]<len(seq)*period-1:raise RuntimeError('trunc '+outname)
def expected(v):return [sum(v)%2,int(sum(v)>=2)]
def crosslast(x,y,level,v):
 k=np.where((y[:-1]<level)&(y[1:]>=level)if v else(y[:-1]>level)&(y[1:]<=level))[0]
 if not len(k):return None
 k=k[-1];return x[k]+(level-y[k])*(x[k+1]-x[k])/(y[k+1]-y[k])
fails=[];arcs=[];ener=[];gl=[]
for i,w in enumerate(seq):
 ix=np.argmin(abs(t-((i+1)*period-20)));actual=ar[ix,4:6];ex=expected(w)
 if any((y<.9*vdd if e else y>.1*vdd) for y,e in zip(actual,ex)):fails.append([i,w,actual.tolist(),ex])
for i,(a,b) in enumerate(edges):
 idx=i+1;start=idx*period;end=(idx+1)*period-20;m=(t>=start)&(t<=end);x=t[m];y=ar[m,4:6]
 single=sum(u!=v for u,v in zip(a,b))==1
 for j,(u,v) in enumerate(zip(expected(a),expected(b))):
  if u==v:
   ex=(y[:,j].max() if not v else vdd-y[:,j].min())/vdd
   if ex>.5:gl.append([a,b,['S','CO'][j],float(ex)])
   continue
  hit=crosslast(x,y[:,j],vdd/2,v)
  if hit is None:fails.append(['missing crossing',a,b,j]);continue
  s1=crosslast(x,y[:,j],(.1 if v else .9)*vdd,v);s2=crosslast(x,y[:,j],(.9 if v else .1)*vdd,v)
  arcs.append(dict(a=a,b=b,out=['S','CO'][j],delay_ps=float(hit-start-ramp/2),single=single,slew_ps=float(s2-s1)if s1 is not None and s2 is not None else None))
 i0=np.argmin(abs(t-start));i1=np.argmin(abs(t-(idx+1)*period));bb=ar[i0:i1+1]
 if mode=='ideal': pi=-np.sum(bb[:,1:4]*bb[:,7:10],axis=1)
 else:
  # Exact PWL input voltages at external ideal sources, not distorted FA pin voltage.
  dt=(bb[:,0]*1e12-start);exv=[]
  for k in range(3):
   if a[k]==b[k]:exv.append(np.full(len(dt),vdd*a[k]))
   else:exv.append(vdd*(a[k]+(b[k]-a[k])*np.clip(dt/ramp,0,1)))
  pi=-vdd*bb[:,10]-np.sum(np.stack(exv,axis=1)*bb[:,7:10],axis=1)
 pd=-vdd*bb[:,6];pl=-vdd*bb[:,11]
 E=[float(np.trapezoid(q,bb[:,0])*1e15)for q in [pd,pi,pl,pd+pi,pd+pi+pl]];ener.append(E)
def dm(as_):
 return dict(max_delay_ps=max((a['delay_ps']for a in as_),default=None),avg_delay_ps=float(np.mean([a['delay_ps']for a in as_]))if as_ else None,max_slew_ps=max((a['slew_ps']for a in as_ if a['slew_ps'] is not None),default=None))
ans=dict(label=label,corner=corner,VDD=vdd,mode=mode,load_fF=(None if mode=='fo4' else load),input_slew_ps=20.,interval_ps=period,samples=len(seq),failure_count=len(fails),failures=fails,arcs=len(arcs),S=dm([a for a in arcs if a['out']=='S']),CO=dm([a for a in arcs if a['out']=='CO']),all=dm(arcs),glitches_count=len(gl),glitches=gl,total_energy_fJ=dict(zip(['DUT_VDD','driver_and_input','FO4_VDD','DUT_plus_input','all_including_FO4'],np.mean(ener,axis=0).tolist())),delay_arcs=arcs)
(R/(outname+'.json')).write_text(json.dumps(ans,indent=2))
print(outname,'fails',len(fails),'max delay ps',ans['all']['max_delay_ps'],'energy fJ',ans['total_energy_fJ']['DUT_plus_input'],'glitches',len(gl),flush=True)
# Only keep selected raw waveforms; all arcs and glitches retained above.
if mode=='driver' and corner=='tt' and abs(vdd-.7)<1e-8:
 k=edges.index(((0,0,0),(0,1,0)));m=(t-(k+1)*period>=-10)&(t-(k+1)*period<=160);subar=ar[m].copy();subar[:,0]*=1e12;subar[:,0]-=(k+1)*period
 np.savetxt(R/(outname+'_waveform.csv'),subar,delimiter=',',header='relative_ps,A,B,CI,S,CO,I_VDD,I_VA,I_VB,I_VCI,I_VD,I_VL',comments='')
data.unlink()
