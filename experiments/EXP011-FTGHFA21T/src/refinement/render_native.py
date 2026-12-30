from pathlib import Path
from klayout import db,lay
import sys,json
D=Path(sys.argv[1]);O=Path(sys.argv[2])
p=D/'ftghfa.gds'; m=json.load(open(D/'metrics.json'));W,H=m['width_nm']/1000,m['height_nm']/1000
v=lay.LayoutView(); v.load_layout(str(p),0)
v.load_layer_props(__import__('os').environ['ASAP7_LAYER_PROPS'],True)
v.max_hier();v.zoom_box(db.DBox(-.03,-.03,W+.03,H+.03));v.set_config('background-color','#000000')
v.save_image_with_options(str(O),round((W+.06)*2300),round((H+.06)*2300),1,1,1,db.DBox(-.03,-.03,W+.03,H+.03),False)
