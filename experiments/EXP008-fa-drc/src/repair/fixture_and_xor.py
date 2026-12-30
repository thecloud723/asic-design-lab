import pathlib,json,shutil
from klayout import db
s=pathlib.Path('v10s2452o0f0p40r0m2e14.5');d=pathlib.Path('fix02')
orig=db.Layout();orig.read(str(s/'fa16_12t.gds'))
patch=db.Layout();patch.read(str(d/'fa16_12t.gds'))
l=db.Layout();l.read(str(s/'tap_fixed.gds'));c=l.cell('FA16_PTL_12T_R');src=patch.top_cell()
eq={}
for k in [100,1,2,7,10,11,12,13,16,17,18,88,19,21]:
 a=db.Region(orig.top_cell().begin_shapes_rec(orig.layer(k,0))).merged()
 b=db.Region(src.begin_shapes_rec(patch.layer(k,0))).merged()
 eq[k]={'xor_area_nm2':(a^b).area()/16.0,'equal':(a^b).is_empty()}
assert all(x['equal'] for x in eq.values()),eq
for info in patch.layer_infos():
 dstsh=c.shapes(l.layer(info));dstsh.clear()
 for sh in src.shapes(patch.layer(info)).each():dstsh.insert(sh)
l.write(str(d/'tap_fixed.gds'))
shutil.copy(s/'tap_fixed.cdl',d/'tap_fixed.cdl')
json.dump(eq,open(d/'base_geometry_XOR.json','w'),indent=2)
json.dump({'width_nm':540,'height_nm':432,'sites':10,'area_um2':.23328,'fixture_width_nm':648,'fixture_area_um2':.279936,'nfin':2},open(d/'metrics.json','w'),indent=2)
