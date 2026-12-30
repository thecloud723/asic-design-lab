from pathlib import Path
from klayout import db,lay
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
import sys, json
P=Path(__file__).parent; D=P/sys.argv[1]; q=db.LayoutVsSchematic();q.read(str(D/'lvs.lvsdb'));c=next(q.netlist().each_circuit());meta=json.load(open(D/'metrics.json'))
for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc']:fm.fontManager.addfont(f)
plt.rcParams['font.family']=[fm.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name(),'DejaVu Sans']
W=meta['width_nm']/1000;H=.432
v=lay.LayoutView();v.load_layout(str(D/'fa16_12t.gds'),False);v.load_layer_props(str(P/'validator/pdk/asap7.lyp'));v.max_hier()
markers=[];ds=[]
for a in c.each_device():
 ref=q.xref().other_device_for(a);x=a.trans.disp.x;y=a.trans.disp.y;ds.append((ref.name,x,y,a.parameter('W')))
 col=0xffffff if ref.name[0]=='P' else 0x00eeff
 mk=lay.Marker(v);mk.set_box(db.DBox(x-.024,y-.031,x+.024,y+.031));mk.frame_color=col;mk.color=col;mk.line_width=5;mk.dither_pattern=-1;mk.halo=1;markers.append(mk)
bounds=(-.035,W+.035,-.045,H+.045)
v.save_image_with_options(str(D/'native-annotated.png'),int((bounds[1]-bounds[0])*3000),int((bounds[3]-bounds[2])*3000),1,1,1,db.DBox(bounds[0],bounds[2],bounds[1],bounds[3]),False)
f,ax=plt.subplots(figsize=(11,9),facecolor='white',constrained_layout=True)
ax.imshow(Image.open(D/'native-annotated.png'),extent=bounds,origin='upper',aspect='equal');ax.axis('off')
for n,x,y,w in ds:
 col='white' if n[0]=='P' else '#00eeff'
 yy=y+(.033 if y in [0.054,0.270] else -.033)
 # numbers offset slightly within row; row positions actual extraction
 ax.text(x,yy,n,ha='center',va='center',fontsize=12,color=col,fontweight='bold',bbox=dict(fc='black',ec='none',pad=1.5),zorder=20)
for yy,name in [(0,'VSS'),(.216,'VDD 共享电源轨'),(.432,'VSS')]:
 ax.annotate(name,xy=(W,yy),xytext=(W+.07,yy),ha='left',va='center',fontsize=11,color='#083e75',fontweight='bold',arrowprops=dict(arrowstyle='->',lw=1.5,color='#083e75'))
ax.set_xlim(-.085,W+.20)
for y,label,co in [(.054,'NMOS 4 个','#006f95'),(.162,'PMOS 4 个','#333333'),(.270,'PMOS 4 个','#333333'),(.378,'NMOS 4 个','#006f95')]:ax.annotate(label,xy=(0,y),xytext=(-.07,y),ha='right',va='center',fontsize=11,color=co,fontweight='bold',arrowprops=dict(arrowstyle='->',color=co,lw=1.4))
ax.set_title('2026 Ramesh 16T FA 双行 6T | 540 × 432 nm（10 sites，2 Fin/管）\n原始 GDS + LVS 实际器件位置标注',fontsize=17,fontweight='bold')
f.savefig(D/'12T-双行版图标注.png',dpi=170,facecolor='white',bbox_inches='tight');plt.close(f)
