from sim import *
# Two polarity patterns each n, worst C-out transit; positive C paths.
def run(name,n,pol):
 cdls={'ramesh':'fa16_2026_ramesh.cdl','old16':'fa16_1992.cdl','std28':'fa24_6t_library.cdl'}
 sub={'ramesh':'FA16_RAMESH_2026','old16':'FA16_PTL_12T_R','std28':'FAxp33_ASAP7_6t_R'}
 tag=f'cascade-{name}-{n}bit-{pol}'
 work=R/'run'/tag;work.mkdir(exist_ok=True);(work/'.spiceinit').write_text(f'osdi {OSDI}\n')
 s=f'''* separate circuit-level prelayout carry-chain test
.lib {LIB} tt
{convert((R/cdls[name]).read_text())}
{convert((R/'inverter_2fin.cdl').read_text())}
.temp 25
VDD vdd 0 .7
VD drv 0 .7
VC eci 0 PWL(0 0 1000p 0 1025p .7 2000p .7 2025p 0 3000p 0)
XDI eci nci drv 0 INV2F
XDO nci c0 drv 0 INV2F
'''
 for b in range(n):
  if pol=='a1':a=1
  elif pol=='a0':a=0
  else:a=b%2
  y=1-a
  s+=f'VA{b} a{b} 0 {a*.7:g}\nVB{b} b{b} 0 {y*.7:g}\n'
  if name=='std28':
   s+=f'XFA{b} a{b} b{b} c{b} cn{b} sn{b} vdd 0 {sub[name]}\nXIS{b} sn{b} s{b} vdd 0 INV2F\nXIC{b} cn{b} c{b+1} vdd 0 INV2F\n'
  else:s+=f'XFA{b} a{b} b{b} c{b} s{b} c{b+1} vdd 0 {sub[name]}\n'
  s+=f'CS{b} s{b} 0 1f\n'
 s+=f'CC c{n} 0 1f\n.options reltol=1e-4\n.control\nset wr_vecnames\nset wr_singlescale\ntran .5p 3000p\nwrdata data.dat v(eci) '
 s+=' '.join(f'v(c{b})' for b in range(n+1))+' '+' '.join(f'v(s{b})' for b in range(n))+' i(vdd) i(vd) i(vc)\nquit\n.endc\n.end\n'
 (work/'bench.sp').write_text(s)
 with (work/'ngspice.log').open('w') as f:r=subprocess.run([str(NG),'-b','bench.sp'],cwd=work,stdout=f,stderr=subprocess.STDOUT)
 data=work/'data.dat'
 if r.returncode or not data.exists():raise RuntimeError(f'{tag}: {(work/"ngspice.log").read_text()[-500:]}')
 a=np.loadtxt(data,skiprows=1);t=a[:,0]*1e12
 if t[-1]<2999:raise RuntimeError('truncated '+tag)
 fail=[];delay=[];energy=[]
 for i,u in enumerate([0,1,0]):
  ex_c=u*.7;ex_s=(1-u)*.7;j=np.argmin(abs(t-(1000*(i+1)-20)))
  cc=a[j,2:3+n];ss=a[j,3+n:3+2*n]
  if np.any(abs(cc-ex_c)>.07) or np.any(abs(ss-ex_s)>.07):fail.append({'t':t[j],'expected_C':ex_c,'C':cc.tolist(),'S':ss.tolist()})
 for i,up in enumerate([1,0]):
  start=1000*(i+1);sel=(t>=start)&(t<=start+980);tt=t[sel]
  delays=[cross(tt,a[sel,2+k],.35,up) for k in range(n+1)]
  delays=[v-start-12.5 if v is not None else None for v in delays]
  sl1=cross(tt,a[sel,n+2],.07 if up else .63,up);sl2=cross(tt,a[sel,n+2],.63 if up else .07,up)
  delay.append({'rise':bool(up),'C_by_stage_ps':delays,'C_out_delay_ps':delays[-1],'C_out_slew_ps':None if sl1 is None or sl2 is None else sl2-sl1})
  bb=a[sel]; pwr=-.7*(bb[:,-3]+bb[:,-2])-bb[:,1]*bb[:,-1];energy.append(float(np.trapezoid(pwr,bb[:,0])*1e15))
 ans={'name':name,'n':n,'propagate_pattern':pol,'failures':fail,'C_out_results':delay,'max_ps':max(x['C_out_delay_ps'] for x in delay if x['C_out_delay_ps'] is not None),'avg_energy_fJ':float(np.mean(energy))}
 (R/'results'/f'{tag}.json').write_text(json.dumps(ans,indent=2))
 print(tag,len(fail),ans['max_ps'],ans['avg_energy_fJ'],flush=True)
if __name__=='__main__':
 import sys
 run(sys.argv[1],int(sys.argv[2]),sys.argv[3])
