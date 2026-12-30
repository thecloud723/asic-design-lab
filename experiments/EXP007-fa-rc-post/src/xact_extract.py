from pathlib import Path
import re
p=Path('env/6t-xact.sp').read_text()
for role,top in [('FA','FAxp33_ASAP7_6t_R'),('INV','INVx1_ASAP7_6t_R')]:
  d=Path('results')/f'6txact_{role}';d.mkdir(exist_ok=True)
  parts=[]
  # main first then dependent parasitic subcircuits (the simulation parser expects main first)
  main=re.search(r'^\.subckt '+top+r'\b.*?^\.ends(?:[^\n]*)',p,re.M|re.S|re.I)[0]
  children=re.findall(r'^\.subckt PM_'+top+r'%[^\n]*\n.*?^\.ends(?:[^\n]*)',p,re.M|re.S|re.I)
  for s in [main]+children:
   # remove xAct geometry annotations (not model parameters)
   s=re.sub(r'\s*\$[^\n]*','',s)
   s=re.sub(r'^\+\s*$', '',s, flags=re.M)
   s=re.sub(r'^(M\S+)(\s+.*)$',lambda m:'X'+m[1]+re.sub(r'\s+W=\S+','',m[2],flags=re.I),s,flags=re.M)
   parts.append(s)
  (d/'pex.sp').write_text('\n\n'.join(parts)+'\n')
  print(role,len(children),len(parts[0]),len(re.findall(r'^XM',parts[0],re.M)))
