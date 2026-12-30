import sys
from pathlib import Path
from klayout import db
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Patch,Rectangle
from matplotlib.collections import PatchCollection
from matplotlib import patheffects
from matplotlib.ticker import MultipleLocator
D=Path(sys.argv[1]);l=db.Layout();l.read(str(D/'fa16_12t.gds'));c=l.top_cell()
W,H=.540,.432
# Exact polygons from GDS; color/display choices only. All signal/power routing metals and vias included.
pal=[
 (1,'N-Well','#d4efdc','#87a595',.70,.65,'...'),
 (2,'Fin','#b1d1c0','#7d9d90',.45,.35,None),
 (11,'Active','#b6b8bc','#4b5056',.95,.7,None),
 (7,'Gate / Poly','#254abf','#1c2d74',.93,.65,None),
 (10,'Gate cut','#ffffff','#a6b4c0',.87,.55,None),
 (88,'SDT','#9a9da0','#666d73',.31,.35,None),
 (16,'LIG','#b1bbcc','#465369',.92,.65,None),
 (17,'LISD','#9f9fa3','#55595c',.85,.65,None),
 (19,'M1','#e6362f','#9f221b',.94,.85,None),
 (20,'M2','#f9d629','#a68b06',.94,.85,None),
 (30,'M3','#28b0c3','#126875',.92,.85,None),
 (40,'M4','#a57ed0','#694599',.92,.85,None),
 (18,'V0','#262a31','#222222',.26,.8,None),
 (21,'V1','#2c2e30','#222222',.26,.8,None),
 (25,'V2','#2c2e30','#222222',.26,.8,None),
 (35,'V3','#2c2e30','#222222',.26,.8,None),
]
fig,ax=plt.subplots(figsize=(7.3,6.7),facecolor='white')
fig.subplots_adjust(left=.09,right=.98,bottom=.15,top=.97)
for num,lab,fill,edge,alpha,lw,h in pal:
 li=l.find_layer(num,0)
 if li is None:continue
 reg=db.Region(c.begin_shapes_rec(li)).merged()
 for p in reg.each():
  xy=[(q.x*l.dbu,q.y*l.dbu) for q in p.each_point_hull()]
  if len(xy)<3:continue
  ax.add_patch(Polygon(xy,closed=True,facecolor=fill,edgecolor=edge,alpha=alpha,lw=lw,hatch=h,joinstyle='miter'))
# Pin labels from actual GDS labels
pins=[]
for num,dt in [(19,251),(20,251)]:
 li=l.find_layer(num,dt)
 for s in c.shapes(li).each():
  if not s.is_text():continue
  t=s.text; x,y=t.trans.disp.x*l.dbu,t.trans.disp.y*l.dbu
  pins.append((t.string,x,y))
# power names placed outside, signal labels at real GDS locations
for label,x,y in pins:
 if label in ['VDD','VSS']:
  ax.annotate(label,(W,y),(W+.035,y),fontsize=12,fontweight='bold',ha='left',va='center',arrowprops=dict(arrowstyle='-',color='#333',lw=1.1))
 else:
  ax.text(x,y,label,fontsize=10,fontweight='bold',ha='center',va='center',color='#17222e',path_effects=[patheffects.withStroke(linewidth=2.7,foreground='white')])
ax.add_patch(Rectangle((0,0),W,H,fill=False,edgecolor='#3b3b3b',linestyle='--',lw=1.3,zorder=20))
ax.annotate('',(0,H+.035),(W,H+.035),arrowprops=dict(arrowstyle='<->',lw=1.3,color='black'))
ax.text(W/2,H+.044,'540 nm (10 sites)',fontsize=13,ha='center',va='bottom',fontweight='bold')
ax.annotate('',(-.032,0),(-.032,H),arrowprops=dict(arrowstyle='<->',lw=1.3,color='black'))
ax.text(-.047,H/2,'432 nm (2 × 6T)',fontsize=13,ha='center',va='center',rotation=90,fontweight='bold')
ax.set_xlim(-.078,W+.09);ax.set_ylim(-.042,H+.075);ax.set_aspect('equal');ax.axis('off')
handles=[Patch(facecolor=fill,edgecolor=edge,label=lab,alpha=alpha) for num,lab,fill,edge,alpha,lw,h in pal if lab in ['N-Well','Fin','Active','Gate / Poly','Gate cut','LIG','LISD','M1','M2','M3','M4']]
handles.append(Patch(facecolor='#bbbbbb',edgecolor='#222222',label='V0–V3'))
fig.legend(handles=handles,loc='lower center',ncol=6,frameon=False,fontsize=9.4,bbox_to_anchor=(.50,.05),handlelength=1.4,columnspacing=.85)
fig.savefig('FA16_A_ISSCC_style_GDS.png',dpi=240,bbox_inches='tight',facecolor='white')
fig.savefig('FA16_A_ISSCC_style_GDS.svg',bbox_inches='tight',facecolor='white')
