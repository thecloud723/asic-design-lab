from klayout import db
import sys,pathlib,shutil
src=pathlib.Path('low10s510685x9y18sp6v23p40');mode=int(sys.argv[1]);l=db.Layout();l.read(str(src/'fa16_12t.gds'));c=l.top_cell()
def ib(x1,y1,x2,y2):return db.Box(*[round(v*4) for v in [x1,y1,x2,y2]])
def cut(ly,b):
 s=c.shapes(l.layer(ly,0));r=db.Region(s)-db.Region(ib(*b));s.clear()
 for p in r.each():s.insert(p)
def add(ly,b):c.shapes(l.layer(ly,0)).insert(ib(*b))
# Trim non-contact excess at both M1 corner pairs, leave contacts and metal continuity.
if mode&1:
 cut(19,(260,81,280,90));cut(19,(287,90,307,99))
if mode&2:
 cut(19,(260,261,280,270));cut(19,(224,270,253,279))
 # min area isolated pad requires 28.25nm length, move lower edge 1.5nm only
 add(19,(261,232.5,279,234))
# shift two via locations 4nm along their physical M1 verticals, M2 route jog.
if mode&4:
 # B-like M2 track y90 (x324), shift via down to86; route to via with same width.
 cut(21,(315,81,333,99));add(21,(315,77,333,95))
 cut(20,(300,81,348,99));add(20,(300,77,348,95))
 # preserve 18nm width at joins by full jog at boundaries
 add(20,(292,77,310,99));add(20,(338,77,356,99))
 # second V1 x270 y72 next to x243 y36; shift up 5nm to77.
 cut(21,(261,63,279,81));add(21,(261,68,279,86))
 # V1 at corner of M2 existing step use full M2 jog block matching width.
 add(20,(261,68,279,86))
 # geometry may fail; exact deck verifies
out=src.parent/(src.name+'_p4_'+str(mode));out.mkdir(exist_ok=True);l.write(str(out/'fa16_12t.gds'));shutil.copy(src/'fa16_12t.cdl',out/'fa16_12t.cdl');shutil.copy(src/'metrics.json',out/'metrics.json')
