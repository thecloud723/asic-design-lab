from klayout import db
from pathlib import Path
import sys,json
d=Path(sys.argv[1]);l=db.Layout();l.read(str(d/'fa16_12t.gds'));fa=l.cell('FA16_PTL_12T_R')
lib=db.Layout();lib.read(__import__('os').environ['ASAP7_TAP_GDS'])
st=lib.cell('TAPCELL_ASAP7_6t_R_OPENRULE');assert st
c=l.create_cell(st.name);c.copy_tree(st)
w=round(json.load(open(d/'metrics.json'))['width_nm']*4)
top=l.create_cell('FA16_TAP_FIXED');top.insert(db.CellInstArray(fa.cell_index(),db.Trans(0,False,0,0)))
for y,mirror in [(0,False),(1728,True)]:top.insert(db.CellInstArray(c.cell_index(),db.Trans(0,mirror,w,y)))
l.write(str(d/'tap_fixed.gds'))
