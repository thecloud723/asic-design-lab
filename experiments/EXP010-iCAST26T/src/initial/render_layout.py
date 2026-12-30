from pathlib import Path
from klayout import db,lay
import sys,json
P=Path(__file__).resolve().parent;D=P/sys.argv[1];m=json.load(open(D/'metrics.json'));W=m['width_nm']/1000;H=m['height_nm']/1000
v=lay.LayoutView();v.load_layout(str(D/'yang26.gds'),False);v.load_layer_props(str(P/'validator/pdk/asap7.lyp'));v.max_hier()
v.save_image_with_options(str(D/'gds.png'),int((W+.06)*2000),int((H+.06)*2000),1,1,1,db.DBox(-.03,-.03,W+.03,H+.03),False)
