from pathlib import Path
import re
R=Path(__file__).resolve().parent
p=R/'v18s19022o0f0p35r0m2e14.5_yang324'
for src,name,orig in [(p/'pex.sp','YANG26_FIX324','YANG26_PHYS32'),(p/'tap_pex.sp','YANG26_TAP324','YANG26_TAP_FIXED')]:
 s=src.read_text().replace('\\$','n_internal_').replace('$','n_internal_')
 s=s.replace(orig,name);(R/(name+'.sp')).write_text(s)
s=(R/'simulate_rc_euler.py').read_text()
M=Path(__import__('os').environ['FA_SPICE_ENV'])
s=s.replace("M=R.parent/'simenv'","M=Path('"+str(M)+"')")
s=s.replace("(M/'spiceinit').read_text()",repr('osdi '+str(M/'pdk/libs.tech/ngspice/osdi/bsimcmg.osdi')+'\n'))
(R/'simulate_repaired.py').write_text(s)
