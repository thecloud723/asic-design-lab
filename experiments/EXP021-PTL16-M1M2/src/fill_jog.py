from klayout import db
import sys,pathlib,shutil
src=pathlib.Path('low10s510685x9y18sp6v23p40_p4_4_geo3');x=float(sys.argv[1]);l=db.Layout();l.read(str(src/'fa16_12t.gds'));c=l.top_cell()
c.shapes(l.layer(20,0)).insert(db.Box(*[round(v*4) for v in (294,77,x,99)]))
out=src.parent/(src.name+'_fill'+str(x));out.mkdir(exist_ok=True);l.write(str(out/'fa16_12t.gds'));shutil.copy(src/'fa16_12t.cdl',out/'fa16_12t.cdl');shutil.copy(src/'metrics.json',out/'metrics.json')
