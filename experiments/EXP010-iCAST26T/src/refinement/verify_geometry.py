from klayout import db
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parent
def comp(orig,new):
 a,b=db.Layout(),db.Layout();a.read(str(orig));b.read(str(new));r={}
 for ln in (100,1,2,7,10,11,12,13,16,17,18,88,19,21):
  A=db.Region(a.top_cell().begin_shapes_rec(a.layer(ln,0)));B=db.Region(b.top_cell().begin_shapes_rec(b.layer(ln,0)))
  r[str(ln)]=(A^B).is_empty()
 return r
res={}
for p in R.glob('v*yang324'):
 if (p/'pex.sp').exists():
  res[p.name]=comp(R/'layouts/v18s19000o0f0p35r0m2e14.5_yang324/yang26.gds',p/'yang26.gds')
for p in R.glob('v*yang270pen'):
 if p.name.startswith('v18s23023'):
  res[p.name]=comp(R/'layouts/v18s19000o0f0p35r0m2e14.5_yang270/yang26.gds',p/'yang26.gds')
(R/'geometry_verified.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))
