from pathlib import Path
from klayout import db,lay
B=Path('.');L=Path(__import__('os').environ['ASAP7_LYP'])
for fn,dim,out in [('fix02/fa16_12t.gds',(540,432),'Old16T-after-native.png'),('fix02/tap_fixed.gds',(648,432),'Old16T-tap-fixture-native.png'),('v10s2452o0f0p40r0m2e14.5/fa16_12t.gds',(540,432),'Old16T-before-native.png')]:
 W,H=dim[0]/1000,dim[1]/1000
 v=lay.LayoutView();v.load_layout(fn,False);v.load_layer_props(str(L));v.max_hier()
 v.save_image_with_options(str(B/'figures'/out),round((W+.06)*2300),round((H+.06)*2300),1,1,1,db.DBox(-.03,-.03,W+.03,H+.03),False)
