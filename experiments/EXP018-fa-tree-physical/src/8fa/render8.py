from pathlib import Path
from klayout import db,lay
D=Path(__file__).parent
for k in ['R16','I24']:
 p=D/(k+'_TREE8.gds');a=db.Layout();a.read(str(p));b=a.top_cell().bbox();z=a.dbu
 x1,y1,x2,y2=[v*z for v in (b.left,b.bottom,b.right,b.top)]
 print(k,'bbox',x1,y1,x2,y2,'area',(x2-x1)*(y2-y1))
 v=lay.LayoutView();v.load_layout(str(p),False);v.load_layer_props(str(D/'inputs/asap7.lyp'));v.max_hier()
 w=2500;h=int(w*(y2-y1+.08)/(x2-x1+.08))
 v.save_image_with_options(str(D/(k+'8-native.png')),w,h,1,1,1,db.DBox(x1-.04,y1-.04,x2+.04,y2+.04),False)
