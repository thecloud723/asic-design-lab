from klayout import db
import sys,pathlib,shutil
src=pathlib.Path('low10s510685x9y18sp6v23p40_p4_4');mode=int(sys.argv[1]);l=db.Layout();l.read(str(src/'fa16_12t.gds'));c=l.top_cell()
def ib(x1,y1,x2,y2):return db.Box(*[round(v*4) for v in [x1,y1,x2,y2]])
def cut(ly,b):
 s=c.shapes(l.layer(ly,0));r=db.Region(s)-db.Region(ib(*b));s.clear()
 for p in r.each():s.insert(p)
def add(ly,b):c.shapes(l.layer(ly,0)).insert(ib(*b))
if mode&1:
 # first corner: relocate V1 down in vertical M2 stub, trim M1 to actual V0 upper edge
 cut(21,(261,243,279,261));add(21,(261,240,279,258))
 cut(20,(255.5,258,284.5,261))
 cut(19,(260,261,280,270));cut(19,(224,270,253,279));add(19,(261,232.5,279,234))
if mode&2:
 # second corner: relocate V1 (+10,-9) relative to p4_4, shift local M2
 cut(21,(261,68,279,86));add(21,(271,59,289,77))
 cut(19,(260,79,280,90));cut(19,(287,90,307,99));add(19,(261,59,289,79))
 # preserve M2 horizontal width and contact area; original bend at x264.5, y81.
 cut(20,(255.5,63,300,99))
 add(20,(255.5,59,299,77))
 add(20,(237.5,59,273.5,81))
 add(20,(281,59,299,99))
 # right horizontal M2 already exists at 81..99 after x300; overlap 1nm bridge 
 add(20,(281,81,301,99))
out=src.parent/(src.name+'_geo'+str(mode));out.mkdir(exist_ok=True);l.write(str(out/'fa16_12t.gds'));shutil.copy(src/'fa16_12t.cdl',out/'fa16_12t.cdl');shutil.copy(src/'metrics.json',out/'metrics.json')
