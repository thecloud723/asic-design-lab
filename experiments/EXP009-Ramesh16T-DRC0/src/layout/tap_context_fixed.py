from klayout import db
from pathlib import Path
import sys,json
d=Path(sys.argv[1]);l=db.Layout();l.read(str(d/'fa16_12t.gds'));fa=l.cell('FA16_RAMESH_2026')
lib=db.Layout();lib.read('lib6t.gds');st=lib.cell('TAPCELL_ASAP7_6t_R');c=l.create_cell(st.name+'_OPENRULE');c.copy_tree(st)
# fixed local GCUT: 3nm stock clearance becomes 4.5nm in this independent open deck
for sh in c.shapes(l.layer(10,0)).each():
 b=sh.bbox()
 if b.bottom==336 and b.top==528:sh.box=db.Box(b.left,342,b.right,522)
w=round(json.load(open(d/'metrics.json'))['width_nm']*4)
top=l.create_cell('FA16_TAP_FIXED')
top.insert(db.CellInstArray(fa.cell_index(),db.Trans(0,False,0,0)))
for y,mirror in [(0,False),(1728,True)]:
 top.insert(db.CellInstArray(c.cell_index(),db.Trans(0,mirror,w,y)))
l.write(str(d/'tap_fixed.gds'))
