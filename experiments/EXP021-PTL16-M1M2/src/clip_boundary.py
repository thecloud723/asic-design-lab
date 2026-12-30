from klayout import db
import pathlib,shutil,sys
src=pathlib.Path('low10s510685x9y18sp6v23p40_p4_4_geo3_fill311.0')
l=db.Layout();l.read(str(src/'fa16_12t.gds'));c=l.top_cell()
# Only clip M2 signal metal beyond left/right nominal site; keep ordinary upper/lower rail geometry.
idx=l.layer(20,0);s=c.shapes(idx);r=db.Region(s).merged()
clip=r&db.Region(db.Box(0,-100000,2160,100000))
s.clear()
for p in clip.each():s.insert(p)
out=src.parent/(src.name+'_clip');out.mkdir(exist_ok=True)
l.write(str(out/'fa16_12t.gds'));shutil.copy(src/'fa16_12t.cdl',out/'fa16_12t.cdl');shutil.copy(src/'metrics.json',out/'metrics.json')
print('removed M2 area nm2',(r-clip).area()/16)
