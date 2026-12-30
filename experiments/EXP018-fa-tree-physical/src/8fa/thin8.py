from pathlib import Path
from klayout import db,lay
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
D=Path(__file__).parent
LYP=D/'inputs/asap7.lyp'
colors={1:'#a3d8a0',2:'#f4c590',3:'#b3cf87',4:'#bcdab3',5:'#e49374',7:'#d1bd87',8:'#a6cfd5',10:'#dc986a',11:'#9f85bf',12:'#719bc4',13:'#a0c0b3',14:'#a99689',15:'#d77871',16:'#97abd0',17:'#cfa78d',18:'#555555',19:'#d0664a',20:'#e0a636',21:'#736887',25:'#5e645f',30:'#2479be',35:'#6e776c',40:'#377ea3',45:'#536b7a',50:'#994a99'}
for k in ['R16','I24']:
 n=k+'_TREE8'; p=D/(n+'.gds'); a=db.Layout();a.read(str(p));c=a.top_cell();b=c.bbox(); z=a.dbu
 x1,y1,x2,y2=[v*z for v in (b.left,b.bottom,b.right,b.top)]
 v=lay.LayoutView();v.load_layout(str(p),False);v.load_layer_props(str(LYP));v.max_hier()
 w=1700; h=int(w*(y2-y1+.08)/(x2-x1+.08))
 v.save_image_with_options(str(D/(k+'8-native.png')),w,h,1,1,1,db.DBox(x1-.04,y1-.04,x2+.04,y2+.04),False)
 fig,ax=plt.subplots(figsize=(11,4 if k=='R16' else 3.7));ax.set_aspect('equal')
 for idx in a.layer_indices():
  i=a.get_info(idx); bn=i.layer
  if i.datatype!=0 or bn not in colors:continue
  for q in c.shapes(idx).each():
   if not (q.is_box() or q.is_polygon() or q.is_path()):continue
   if q.is_box() or bn>=18:
    bb=q.bbox(); x,y,wid,hei=bb.left*z,bb.bottom*z,bb.width()*z,bb.height()*z
    if bn in (19,20,30,40,50):
     ax.add_patch(Rectangle((x,y),wid,hei,color=colors[bn],alpha=.15,lw=0))
     if wid>hei*1.4: y+=hei*.34;hei*=.32
     elif hei>wid*1.4:x+=wid*.34;wid*=.32
    ax.add_patch(Rectangle((x,y),wid,hei,facecolor=colors[bn],edgecolor='none',alpha=.75))
   else:
    poly=q.polygon if q.is_polygon() else q.path.polygon()
    ax.add_patch(Polygon([(p.x*z,p.y*z) for p in poly.each_point_hull()],closed=True,facecolor=colors[bn],alpha=.38,lw=0))
 meta={'instances':([[ 'FA16_TAP_FIXED', 864*i,0] for i in range(8)] if k=='R16' else [])}
 if k=='I24':
  x=0
  for name in ['FAx1']*4+['INVx1']*4+['FAx1']*4+['INVx1']:
   w0=756 if name.startswith('FA') else 162;meta['instances']+=[[name,x,0],['TAPCELL',x+w0,0]];x+=w0+108
 for name,x,y in meta['instances']:
  wid=648 if k=='R16' else (756 if name.startswith('FA') else 162 if name.startswith('INV') else 108)
  hei=432 if k=='R16' else 270
  ax.add_patch(Rectangle((x/1000,y/1000),wid/1000,hei/1000,fill=False,ls='--',lw=.6,edgecolor='#333'))
  ax.text((x+wid/2)/1000,(y+hei+10)/1000,'16T+tap' if k=='R16' else name.split('_')[0],fontsize=7,ha='center')
 ax.set_xlim(x1-.04,x2+.035);ax.set_ylim(y1-.035,y2+.05);ax.set_xlabel('µm');ax.set_ylabel('µm');ax.set_title(n+' — geometry-derived, display-only thin metal')
 ax.legend(handles=[Rectangle((0,0),1,1,color=colors[j],label='M'+str([19,20,30,40,50].index(j)+1)) for j in [19,20,30,40,50]],loc='upper center',bbox_to_anchor=(.5,-.15),ncol=5,frameon=False)
 fig.savefig(D/(k+'8-thin.png'),dpi=180,bbox_inches='tight');plt.close(fig)
