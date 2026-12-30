from klayout import db
import sys, glob, json, pathlib
P=pathlib.Path(__file__).parent
def count(l,c,layer,dist):
 li=l.find_layer(layer,0)
 if li is None:return 0
 r=db.Region(c.begin_shapes_rec(li)).merged()
 return r.space_check(round(dist/l.dbu/1000)).size()
a=[]
for s in sys.argv[1:]:
 for d in glob.glob(s):
  p=pathlib.Path(d)
  if not p.is_dir() or not (p/'fa16_12t.gds').exists():continue
  l=db.Layout();l.read(str(p/'fa16_12t.gds'));c=l.top_cell()
  m=json.load(open(p/'metrics.json'))
  # approximate minimum physical geometric DRC size, not official count
  b=[count(l,c,25,23),count(l,c,35,18),count(l,c,30,20),count(l,c,40,24),count(l,c,20,20)]
  a.append((sum(b),b,m['sites'],m['routing_nodes'],p.name))
a.sort()
print(json.dumps(a,indent=2))
