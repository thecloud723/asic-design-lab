#!/usr/bin/env python3
"""Actual 2025 companion Fig. 4 alternating-polarity RCA and control chain.
Not the Integration 2026 target reproduction; no layout/PEX. Carry-only critical
propagate test, fixed A/B. Real front-end INV chain, consistent sum/final load.
"""
from pathlib import Path
import numpy as np,subprocess,json,sys,re
R=Path(__file__).resolve().parent; E=R.parent/'simenv';X=E/'usrroot/usr/bin/ngspice';LIB=E/'pdk/libs.tech/ngspice/models/asap7.lib';D=R/'rca'; D.mkdir(exist_ok=True);(D/'.spiceinit').write_text((E/'spiceinit').read_text())
label,vt,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
vdd=.7
if label.startswith('FTGHFA'):
 local='\n'.join((R/f'FTGHFA21_{m}.sp').read_text() for m in ('00','01','10'))
 name='FTGHFA21_00'
elif label=='ref16':
 local=re.sub(r'^M','X',(R/'reference16.cdl').read_text(),flags=re.M)
 name='FA16_PTL_12T_R'
else:
 local=re.sub(r'^M','X',(R/'reference24.cdl').read_text(),flags=re.M)
 local+='\n.subckt REF28 A B CI S CO VDD VSS\nXFA A B CI CON SN VDD VSS FAxp33_ASAP7_6t_R\nXIS S SN VDD VDD pmos_rvt l=20n nfin=2\nXIN S SN VSS VSS nmos_rvt l=20n nfin=2\nXCS CO CON VDD VDD pmos_rvt l=20n nfin=2\nXCN CO CON VSS VSS nmos_rvt l=20n nfin=2\n.ends REF28\n';name='REF28'
local=re.sub(r'([np]mos)_(rvt|lvt)',lambda m:m[1]+'_'+vt,local,flags=re.I)
local+='\n.subckt DRV_INV A Y VDD VSS\nXN Y A VSS VSS nmos_rvt l=20n nfin=2\nXP Y A VDD VDD pmos_rvt l=20n nfin=2\n.ends DRV_INV\n'
stem=f'{label}-{vt}-{n}bit-short';(D/f'{stem}.inc').write_text(local)
txt=f"""* A=0 B=1 for every stage; carry propagates through N bits
.lib {LIB} tt
.include {D/f'{stem}.inc'}
.temp 25
VDD vdd 0 {vdd}
VDRV vdrv 0 {vdd}
VA a 0 0
VB b 0 {vdd}
VC ec 0 PWL(0 0 0.2n 0 0.225n {vdd} 1.2n {vdd} 1.225n 0 2.2n 0)
XDI ec nc vdrv 0 DRV_INV
XDO nc c0 vdrv 0 DRV_INV
"""
for i in range(n):
 cell= ('FTGHFA21_01' if i%2==0 else 'FTGHFA21_10') if label=='FTGHFA_alt' else name
 txt+=f'XF{i} a b c{i} s{i} c{i+1} vdd 0 {cell}\nCS{i} s{i} 0 1f\n'
txt+=f"""CC c{n} 0 1f
.options reltol=1e-4 method=gear rshunt=1e12
.control
set wr_vecnames
set wr_singlescale
tran 2p 2.2n
wrdata {D/f'{stem}.dat'} v(ec) v(c0) v(c{n}) v(s{n-1}) i(vdd) i(vdrv) i(va) i(vb) i(vc)
quit
.endc
.end
"""
(D/f'{stem}.sp').write_text(txt)
with (D/f'{stem}.log').open('w') as f:q=subprocess.run([str(X),'-b',str(D/f'{stem}.sp')],cwd=D,stdout=f,stderr=subprocess.STDOUT)
if q.returncode or not (D/f'{stem}.dat').is_file():raise RuntimeError((D/f'{stem}.log').read_text()[-1500:])
a=np.loadtxt(D/f'{stem}.dat',skiprows=1);t=a[:,0]*1e12
if t[-1]<2199:raise RuntimeError('truncated')
fails=[]
# stable c16 output logically equals carry; last sum equals ~carry.
for sample,exp in [(100,0),(1100,1),(2100,0)]:
 ii=np.argmin(abs(t-sample));c,s=a[ii,3:5]
 if abs(c-exp*vdd)>.1*vdd or abs(s-(1-exp)*vdd)>.1*vdd:fails.append([float(sample),float(c),float(s),exp])
delays=[]
for start,v in [(200,1),(1200,0)]:
 m=(t>=start)&(t<start+900);tm=t[m];y=a[m,3]
 k=np.where((y[:-1]<.35)&(y[1:]>=.35) if v else (y[:-1]>.35)&(y[1:]<=.35))[0]
 if len(k):
  j=k[-1];hit=tm[j]+(.35-y[j])*(tm[j+1]-tm[j])/(y[j+1]-y[j]);delays.append(float(hit-start-12.5))
 else: delays.append(None)
# Net energy all sources over fixed windows after EC start, same time interval
energy=[]
for start in [200,1200]:
 m=(t>=start)&(t<=start+900);b=a[m];p=-vdd*b[:,5]-vdd*b[:,6]-vdd*b[:,8]-b[:,1]*b[:,9]
 energy.append(float(np.trapezoid(p,b[:,0])*1e15))
ans={'label':label,'vt':vt,'stage_count':n,'stable_failures':fails,'carry_rise_fall_ps':delays,'all_input_source_and_vdd_mean_fJ':float(np.mean(energy)),'test':'critical carry propagate only A=0 B=1 all bits; external carry 20ps transition; 2Fin RVT input driver; 1fF each sum & final carry'}
(D/f'{stem}.json').write_text(json.dumps(ans,indent=2))
print(stem,ans,flush=True)
