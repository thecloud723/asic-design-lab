from pathlib import Path
from klayout import db
import shutil
base=Path('v30s42008b6o0f0p100r3m2e14.5_low324')
for x in (891,918):
 l=db.Layout();l.read(str(base/'yang26.gds'));c=l.top_cell();li=l.layer(21,0)
 removed=0
 for q in list(c.shapes(li).each()):
  if q.bbox().center()==db.Point(x*4,144*4):q.delete();removed+=1
 assert removed==1,removed
 p=Path(f'via_repair_{x}');p.mkdir(exist_ok=True)
 l.write(str(p/'yang26.gds'));shutil.copy(base/'yang26.cdl',p/'yang26.cdl')
