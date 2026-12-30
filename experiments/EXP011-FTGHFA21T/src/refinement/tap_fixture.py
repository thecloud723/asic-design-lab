from klayout import db
from pathlib import Path
import sys,json
d=Path(sys.argv[1]);l=db.Layout();l.read(str(d/'ftghfa.gds'));fa=l.cell('FTGHFA21_00')
lib=db.Layout();lib.read(__import__('os').environ['ASAP7_TAP_GDS'])
st=next(c for c in lib.each_cell() if 'TAPCELL' in c.name)
c=l.create_cell(st.name);c.copy_tree(st)
w=round(json.load(open(d/'metrics.json'))['width_nm']*4)
top=l.create_cell('FTGHFA21_TAP_FIXED');top.insert(db.CellInstArray(fa.cell_index(),db.Trans(0,False,0,0)))
for y,mirror in [(0,False),(1728,True)]:top.insert(db.CellInstArray(c.cell_index(),db.Trans(0,mirror,w,y)))
l.write(str(d/'tap_fixed.gds'))
