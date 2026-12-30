from klayout import db
from pathlib import Path
import sys
p=Path(sys.argv[1]);h=int(sys.argv[2]);l=db.Layout();l.read(str(p/'isscc12t.gds'));fa=l.cell('ISSCC12T');w=int(__import__("json").load(open(p/"metrics.json"))["width_nm"])
top=l.create_cell('ISSCC12T_TAP_FIXED')
t=l.create_cell('TAPCELL_ADAPTED_'+str(h))
def box(L,x1,y1,x2,y2):t.shapes(l.layer(L,0)).insert(db.Box(*[round(x*4)for x in (x1,y1,x2,y2)]))
def text(L,n,x,y):t.shapes(l.layer(L,251)).insert(db.Text(n,db.Trans(round(x*4),round(y*4))))
# Same physical dimensions as verified two-site public ASAP7 6T tap fixture,
# adapted to custom row height. Upper well/rail shifted, FIN stripes extended,
# midpoint GCUT centered. P-select lower body contact and N-select upper.
box(100,0,0,108,h);box(13,0,0,108,h/2);box(12,0,h/2,108,h);box(1,0,h/2,108,h)
for y in range(0,h,27):box(2,0,y+10,108,y+17)
for x in [27,81]:box(7,x-10,0,x+10,h)
box(10,0,-22,108,22);box(10,0,h-22,108,h+22);box(10,0,h/2-22.5,108,h/2+22.5)
for y,n in [(0,'VSS'),(h,'VDD')]:
    box(16,0,y-8,108,y+8);box(19,0,y-9,108,y+9);box(18,45,y-9,63,y+9);text(19,n,50 if n=='VDD' else 40,y+3)
for a,b in [(27,81),(h-81,h-27)]:
    box(11,46,a,62,b);box(88,42,a,66,b)
box(17,42,0,66,81);box(17,42,h-81,66,h);text(3,'VSS',100,85)
top.insert(db.CellInstArray(fa.cell_index(),db.Trans()))
top.insert(db.CellInstArray(t.cell_index(),db.Trans(0,False,w*4,0)))
top.flatten(1,False);l.write(str(p/'tap_fixed.gds'))
(p/'tap_fixed.cdl').write_text((p/'isscc12t.cdl').read_text().replace('ISSCC12T','ISSCC12T_TAP_FIXED'))
