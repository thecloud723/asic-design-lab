from pathlib import Path
from klayout import db,lay
import sys,json
D=Path(sys.argv[1]);dst=Path(sys.argv[2]);m=json.load(open(D/'metrics.json'))
W,H=m['width_nm']/1000,m['height_nm']/1000
v=lay.LayoutView();v.load_layout(str(D/'isscc12t.gds'),False);v.load_layer_props(__import__('os').environ['ASAP7_LAYER_PROPS']);v.max_hier()
v.save_image_with_options(str(dst),round((W+.06)*2200),round((H+.06)*2200),1,1,1,db.DBox(-.03,-.03,W+.03,H+.03),False)
