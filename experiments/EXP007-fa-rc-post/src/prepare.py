from pathlib import Path
import re,shutil
R=Path.cwd(); P=R.parent
specs=[('fa16_A',P/'exp006_fa16/v10s2452o0f0p40r0m2e14.5','fa16_12t','FA16_PTL_12T_R'),
('fa16_B',P/'exp006_fa16/v12s2386o0f0p40r0m2e14.5','fa16_12t','FA16_PTL_12T_R'),
('fa16_C',P/'exp006_fa16/v10s2236o0f0p40r0m2e14.5','fa16_12t','FA16_PTL_12T_R'),
('fa16_old',P/'exp004_restore/v10s308','fa16_12t','FA16_PTL_12T_R')]
for label,src,stem,top in specs:
 d=R/'results'/label;d.mkdir(exist_ok=True)
 for ext in ['gds','cdl']: shutil.copy(src/f'{stem}.{ext}',d/f'layout.{ext}')
 (d/'top').write_text(top)
 if (src/'metrics.json').exists():shutil.copy(src/'metrics.json',d/'metrics.json')
# 19-site single-row ASAP7 7.5T (all 1 Fin)
d=R/'results/fa16_single';d.mkdir(exist_ok=True)
shutil.copy(P/'exp003_restore/au-medal/trials/cfg-m3-spacing-fixed-08/FA16_PTL/FA16_PTL.gds',d/'layout.gds')
s=(P/'exp003_restore/au-medal/input/fa16.cdl').read_text()
(d/'layout.cdl').write_text(s);(d/'top').write_text('FA16_PTL')
# extract exact CDL circuits, do not black box
for lib,gds,sc in [('6t','6t.gds','asap7sc6t_26'),('75t','75t.gds','asap7sc7p5t_28')]:
 src=(R/'env'/f'{sc}.cdl').read_text()
 for role,top in [('FA','FAxp33_ASAP7_6t_R' if lib=='6t' else 'FAx1_ASAP7_75t_R'),('INV','INVx1_ASAP7_6t_R' if lib=='6t' else 'INVx1_ASAP7_75t_R')]:
  d=R/'results'/f'{lib}_{role}';d.mkdir(exist_ok=True)
  s=re.search(r'^\.SUBCKT '+top+r'\b.*?^\.ENDS[^\n]*',src,re.M|re.S|re.I)[0]
  (d/'layout.cdl').write_text(s+'\n');(d/'top').write_text(top)
  (d/'layout.gds').symlink_to(R/'env'/gds) if not (d/'layout.gds').exists() else None
