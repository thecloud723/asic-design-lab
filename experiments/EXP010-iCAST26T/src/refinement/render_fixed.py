from pathlib import Path
from klayout import db,lay
import sys
R=Path(__file__).resolve().parent
seed=sys.argv[1] if len(sys.argv)>1 else '19022'
p=R/f'v18s{seed}o0f0p35r0m2e14.5_yang324'
L=R/'validator/pdk/asap7.lyp'
def render(gds,dim,name):
    W,H=dim[0]/1000,dim[1]/1000
    v=lay.LayoutView(); v.load_layout(str(gds),False);v.load_layer_props(str(L));v.max_hier()
    v.save_image_with_options(str(R/'figures'/name),round((W+.06)*2300),round((H+.06)*2300),1,1,1,db.DBox(-.03,-.03,W+.03,H+.03),False)
render(p/'yang26.gds',(972,324),'iCAST2025-9T-fixed-native.png')
render(p/'tap_fixed.gds',(1080,324),'iCAST2025-9T-tap-native.png')
