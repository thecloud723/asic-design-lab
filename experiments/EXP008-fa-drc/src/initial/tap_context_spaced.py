from klayout import db
from pathlib import Path
import sys,json
d=Path(sys.argv[1]);l=db.Layout();l.read(str(d/'fa16_12t.gds'));fa=l.cell('FA16_PTL_12T_R')
lib=db.Layout();lib.read('lib6t.gds');st=lib.cell('TAPCELL_ASAP7_6t_R');c=l.create_cell(st.name);c.copy_tree(st)
fc=lib.cell('FILLER_ASAP7_6t_R');f=l.create_cell(fc.name);f.copy_tree(fc)
w=round(json.load(open(d/'metrics.json'))['width_nm']*4)
top=l.create_cell('FA16_TAP_SPACED')
top.insert(db.CellInstArray(fa.cell_index(),db.Trans(0,False,0,0)))
for y,mirror in [(0,False),(1728,True)]:
 top.insert(db.CellInstArray(f.cell_index(),db.Trans(0,mirror,w,y)))
 top.insert(db.CellInstArray(c.cell_index(),db.Trans(0,mirror,w+432,y)))
l.write(str(d/'tap_spaced.gds'))
