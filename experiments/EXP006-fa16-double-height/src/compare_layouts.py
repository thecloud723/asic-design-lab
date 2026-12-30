from klayout import db,lay
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
import sys
P=Path(__file__).resolve().parent
# Exact GDS, common physical scale, no geometry modification.
rows=[
 ('7.5T single row · 19 sites · 1 Fin/device',P.parent/'exp003_restore/au-medal/trials/cfg-m3-spacing-fixed-08/FA16_PTL/FA16_PTL.gds',1.026,.270,'0.27702 µm² · LVS match · 5 DRC markers'),
 ('2×6T double row · 10 sites · 2 Fin/device',P/'v10s2452o0f0p40r0m2e14.5/fa16_12t.gds',.540,.432,'0.23328 µm² · LVS match · 9 DRC markers'),
]
fig,axs=plt.subplots(2,1,figsize=(13,9),facecolor='white',gridspec_kw={'height_ratios':[.45,.62]},constrained_layout=True)
for idx,((name,path,w,h,desc),ax) in enumerate(zip(rows,axs)):
 v=lay.LayoutView();v.load_layout(str(path),False);v.load_layer_props(str(P/'validator/pdk/asap7.lyp'));v.max_hier()
 # nominal boundary plus small margin
 box=db.DBox(-.035,-.035,w+.035,h+.035)
 out=P/f'compare-native-{idx}.png';scale=1800
 v.save_image_with_options(str(out),round((w+.07)*scale),round((h+.07)*scale),1,1,1,box,False)
 ax.imshow(Image.open(out),extent=(-.035,w+.035,-.035,h+.035),origin='upper',aspect='equal');ax.set_xlim(-.045,1.075);ax.set_ylim(-.045,h+.045);ax.axis('off')
 ax.set_title(name+'\n'+desc,fontsize=16,loc='left',fontweight='bold')
fig.suptitle('16T FA: real GDS comparison at the same physical scale',fontsize=20,fontweight='bold')
fig.savefig(P/'16T-single-vs-double.png',dpi=170,bbox_inches='tight')
