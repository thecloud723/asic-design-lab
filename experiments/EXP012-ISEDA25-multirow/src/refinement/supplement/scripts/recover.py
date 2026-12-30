from klayout import db
import json,sys,pathlib
import gen_fa16_m2cap,gen_mrsoft
for name,mod in [('v9s1000390o0f0p100r0m2e14.5',gen_fa16_m2cap),('v10s1301917o0f0p80r0m2e14.5_mrsoft',gen_mrsoft)]:
 orig=pathlib.Path('..')/name
 m=json.load(open(orig/'metrics.json'));mod.data=json.load(open(orig/'placement.json'))
 new=mod.work(m['sites'],m['seed'],1,m['strict'],m['offset'],m['flip'],m['penalty'],14.5)
 if not new:print('FAIL',name);continue
 a=db.Layout();b=db.Layout();a.read(str(orig/'fa16_12t.gds'));b.read(str(new/'fa16_12t.gds'))
 eq=True
 for info in a.layer_infos():
  r=db.Region(a.top_cell().begin_shapes_rec(a.layer(info))).merged();s=db.Region(b.top_cell().begin_shapes_rec(b.layer(info))).merged()
  if not (r^s).is_empty():print(info,'geometry mismatch');eq=False
 print(name,'geometry match',eq,flush=True)
 if eq: (orig/'route.json').write_text((new/'route.json').read_text())
