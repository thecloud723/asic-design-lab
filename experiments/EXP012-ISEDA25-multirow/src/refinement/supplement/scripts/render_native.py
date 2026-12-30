from klayout import lay,db
from pathlib import Path
import sys,json
D=Path(sys.argv[1]);m=json.load(open(D/'metrics.json'));W,H=m['width_nm']/1000,m['height_nm']/1000
v=lay.LayoutView();v.load_layout(str(D/'fa16_12t.gds'),False);v.load_layer_props(__import__('os').environ['ASAP7_LAYER_PROPS']);v.max_hier()
v.save_image_with_options(sys.argv[2],1400,1250,1,1,1,db.DBox(-.02,-.035,W+.02,H+.035),False)
