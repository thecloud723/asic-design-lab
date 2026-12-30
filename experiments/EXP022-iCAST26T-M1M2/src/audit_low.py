from pathlib import Path
from klayout import db,lay
import sys,json,math,os
P=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
L=Path(os.environ['VALIDATOR_DIR'])/'pdk/asap7.lyp'
def inspect(gds,top,label,render=True):
 l=db.Layout();l.read(str(gds));c=l.cell(top);m=json.loads((P/'metrics.json').read_text());W=m['width_nm']+(108 if top.endswith('FIXED') else 0);H=m['height_nm'];u=l.dbu
 stats={}
 for i in l.layer_indexes():
  info=l.get_info(i);r=db.Region(c.begin_shapes_rec(i)).merged()
  if r.is_empty():continue
  stats[f'{info.layer}/{info.datatype}']={'merged_polygons':r.count(),'area_nm2':r.area()*(1000*u)**2}
 prohibit=[str(i) for i in [25,30,35,40,45,50,55,60,65,70,75,80,85,90] if f'{i}/0' in stats]
 if render:
  v=lay.LayoutView();v.load_layout(str(gds),False);v.load_layer_props(str(L));v.max_hier()
  v.save_image_with_options(str(out/(label+'-native.png')),round((W/1000+.06)*1750),round((H/1000+.06)*1750),1,1,1,db.DBox(-.03,-.03,W/1000+.03,H/1000+.03),False)
 return l,c,stats,prohibit,W,H
l,c,s,p,W,H=inspect(P/'yang26.gds','YANG26_PHYS32','9T-30site')
l2,c2,s2,p2,W2,H2=inspect(P/'tap_fixed.gds','YANG26_TAP_FIXED','9T-30site-tap')
# Actual signal pin labels and geometric candidate access via V2 18x18nm, 5nm M2 enclosure in x.
# Candidate at 36nm pitch x offsets 0 and18. This is not an APR pin-access signoff.
access={};pin_rect={}
for n in (19,20):
 tl=l.find_layer(n,251);li=l.find_layer(n,0)
 if tl is None or li is None:continue
 rg=db.Region(c.begin_shapes_rec(li)).merged()
 for t in c.shapes(tl).each():
  if not t.is_text():continue
  pnt=t.text.trans.disp;name=t.text.string
  if name in ('VDD','VSS'):continue
  poly=next((p for p in rg.each() if p.inside(pnt)),None)
  if poly is None:access[name]={'layer':n,'error':'label not contained'};continue
  cand={}
  for off in (0,18):
   arr=[];r=db.Region(poly);q=poly.bbox()
   for x in range(off,W+1,36):
    for y in range(36,H,36):
     box=db.Box((x-14)*4,(y-9)*4,(x+14)*4,(y+9)*4)
     if (db.Region(box)-r).is_empty():arr.append([x,y])
   cand[str(off)]=arr
  access[name]={'layer':'M1' if n==19 else 'M2','label_nm':[pnt.x/4,pnt.y/4],'candidate_access':cand}
  if cand['0'] or cand['18']:
   x,y=(cand['0'] or cand['18'])[0];pin_rect[name]=[n,x-14,y-9,x+14,y+9]
# LEF geometric draft. Shape-level obstacles from merged rectangles trapezoids, excluding pin access windows/rails.
# Legal macro site in public lib may not have 9T row; mark custom row explicitly rather than claim drop-in.
def rect_str(b):
 return ' '.join(f'{v/4000:.5f}' for v in (b.left,b.bottom,b.right,b.top))
lef=['VERSION 5.8 ;','BUSBITCHARS "[]" ;','DIVIDERCHAR "/" ;','MACRO YANG26_V3_30','  CLASS CORE ;','  ORIGIN 0 0 ;',f'  SIZE {W/1000:.5f} BY {H/1000:.5f} ;','  SYMMETRY X ;','  # 9T custom row; no asserted native SITE compatibility']
pins={}
for n,box in pin_rect.items():
 layer,*v=box;pins[n]=(layer,db.Box(*[int(x*4) for x in v]))
for n,y in [('VSS',0),('VDD',H)]:pins[n]=(19,db.Box(0,(y-9)*4,W*4,(y+9)*4))
for n,(layer,b) in pins.items():
 lef+=['  PIN '+n,'    DIRECTION '+('INOUT' if n in ('VDD','VSS') else 'INPUT' if n in ('A','B','CI') else 'OUTPUT')+' ;','    USE '+('POWER' if n=='VDD' else 'GROUND' if n=='VSS' else 'SIGNAL')+' ;','    PORT','      LAYER M'+('1' if layer==19 else '2')+' ;','      RECT '+rect_str(b)+' ;','    END','  END '+n]
lef+=['  OBS']
for n in (19,20):
 li=l.find_layer(n,0);r=db.Region(c.begin_shapes_rec(li)).merged()
 for pn,(layer,b) in pins.items():
  if n==layer:r-=db.Region(b)
 lef+=['    LAYER M'+('1' if n==19 else '2')+' ;']
 for q in r.decompose_convex(): # polygons with Manhattan corners, valid LEF polygon
  pts=list(q.each_point_hull())
  if len(pts)>=3:lef+=['      POLYGON '+' '.join(f'{v/4000:.5f}' for p in pts for v in (p.x,p.y))+' ;']
lef+=['  END','END YANG26_V3_30','END LIBRARY']
(out/'YANG26_V3_30.lef').write_text('\n'.join(lef)+'\n')
a={'cell':s,'cell_prohibited_layers':p,'tap_fixture':s2,'tap_prohibited_layers':p2,'pin_geometric_access':access,'pin_rects_nm':pin_rect,'note':'geometric candidates, no OpenROAD detailed pin access or standard-site qualification'}
(out/'audit.json').write_text(json.dumps(a,indent=2));print(json.dumps(a,indent=2))
