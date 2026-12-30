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
D=Path(sys.argv[1]);l=db.Layout();l.read(str(D/'ftghfa.gds'));c=l.top_cell()
import json
m=json.load(open(D/'metrics.json'));W,H=m['width_nm']/1000,m['height_nm']/1000
STEM=sys.argv[2] if len(sys.argv)>2 else 'FA16_A_ISSCC_style_GDS'
# Exact polygons from GDS; color/display choices only. All signal/power routing metals and vias included.
pal=[
 (1,'N-Well','#d4efdc','#87a595',.70,.65,'...'),
 (2,'Fin','#b1d1c0','#7d9d90',.45,.35,None),
 (11,'Active','#85898d','#343b42',.97,1.2,None),
 (7,'Gate / Poly','#315ecb','#1c2d74',.95,.65,None),
 (10,'Gate cut','#ffffff','#a6b4c0',.87,.55,None),
 (88,'SDT','#acafb2','#666d73',.12,.35,None),
 (16,'LIG','#b1bbcc','#465369',.33,.55,None),
 (17,'LISD','#9f9fa3','#55595c',.27,.55,None),
 (19,'M1','#e6362f','#9f221b',.94,.85,None),
 (20,'M2','#f9d629','#a68b06',.94,.85,None),
 (30,'M3','#28b0c3','#126875',.92,.85,None),
 (40,'M4','#a57ed0','#694599',.92,.85,None),
 (50,'M5','#e78d4c','#a75429',.92,.85,None),
 (60,'M6','#637aab','#32466a',.92,.85,None),
 (70,'M7','#82b5df','#244e70',.92,.85,None),
 (55,'V5','#2c2e30','#222222',.26,.8,None),
 (65,'V6','#2c2e30','#222222',.26,.8,None),
 (18,'V0','#262a31','#222222',.26,.8,None),
 (21,'V1','#2c2e30','#222222',.26,.8,None),
 (25,'V2','#2c2e30','#222222',.26,.8,None),
 (35,'V3','#2c2e30','#222222',.26,.8,None),
 (45,'V4','#2c2e30','#222222',.26,.8,None),
]
fig,ax=plt.subplots(figsize=(7.3,6.7),facecolor='white')
fig.subplots_adjust(left=.09,right=.98,bottom=.17,top=.97)
for num,lab,fill,edge,alpha,lw,h in pal:
 li=l.find_layer(num,0)
 if li is None:continue
 reg=db.Region(c.begin_shapes_rec(li)).merged()
 for p in reg.each():
  xy=[(q.x*l.dbu,q.y*l.dbu) for q in p.each_point_hull()]
  if len(xy)<3:continue
  if num in (19,20,30,40,50,60,70): # actual footprint shown lightly
   ax.add_patch(Polygon(xy,closed=True,facecolor=fill,edgecolor=edge,alpha=.12,lw=.65,joinstyle='miter'))
  elif num in (18,21,25,35,45,55,65): # exact via footprint, not scaled
   ax.add_patch(Polygon(xy,closed=True,facecolor=fill,edgecolor=edge,alpha=.13,lw=.42))
  else:
   ax.add_patch(Polygon(xy,closed=True,facecolor=fill,edgecolor=edge,alpha=alpha,lw=lw,hatch=h,joinstyle='miter'))
 if num in (19,20,30,40,50,60,70):
  # Thin line inside the actual GDS wire rectangle; line center is exact,
  # display width intentionally compressed so FEOL is legible.
  for sh in c.shapes(li).each():
   if not sh.is_box():continue
   b=sh.box.to_dtype(l.dbu);x,y=b.left,b.bottom;w=b.width();h=b.height()
   v=.40 if num in (19,20) else .34
   if w>=h:
    y+=(1-v)*h/2;h*=v
   else:
    x+=(1-v)*w/2;w*=v
   ax.add_patch(Rectangle((x,y),w,h,facecolor=fill,edgecolor=edge,lw=.42,alpha=.98,zorder=10+num/100))
 if num in (18,21,25,35,45,55,65):
  for sh in c.shapes(li).each():
   if not sh.is_box():continue
   b=sh.box.to_dtype(l.dbu);x=(b.left+b.right)/2;y=(b.top+b.bottom)/2
   # small center square for visual connector; faint full footprint remains underneath.
   ww=min(b.width(),b.height())*.30
   ax.add_patch(Rectangle((x-ww/2,y-ww/2),ww,ww,facecolor='#343a41',edgecolor='white',lw=.30,alpha=.98,zorder=15))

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
  ax.text(x,y,label,fontsize=10,fontweight='bold',ha='center',va='center',color='#17222e',zorder=30,path_effects=[patheffects.withStroke(linewidth=2.1,foreground='white')])
ax.add_patch(Rectangle((0,0),W,H,fill=False,edgecolor='#3b3b3b',linestyle='--',lw=1.3,zorder=20))
ax.annotate('',(0,H+.035),(W,H+.035),arrowprops=dict(arrowstyle='<->',lw=1.3,color='black'))
ax.text(W/2,H+.044,f'{W*1000:.0f} nm ({m["sites"]} sites)',fontsize=13,ha='center',va='bottom',fontweight='bold')
ax.annotate('',(-.032,0),(-.032,H),arrowprops=dict(arrowstyle='<->',lw=1.3,color='black'))
ax.text(-.047,H/2,f'{H*1000:.0f} nm (2 × 6T)',fontsize=13,ha='center',va='center',rotation=90,fontweight='bold')
ax.set_xlim(-.078,W+.09);ax.set_ylim(-.042,H+.075);ax.set_aspect('equal');ax.axis('off')
handles=[Patch(facecolor=fill,edgecolor=edge,label=lab,alpha=alpha) for num,lab,fill,edge,alpha,lw,h in pal if lab in ['N-Well','Fin','Active','Gate / Poly','Gate cut','LIG','LISD','M1','M2','M3','M4','M5']]
handles.append(Patch(facecolor='#bbbbbb',edgecolor='#222222',label='V0–V4'))
fig.legend(handles=handles,loc='lower center',ncol=7,frameon=False,fontsize=9.4,bbox_to_anchor=(.50,.06),handlelength=1.4,columnspacing=.70)
fig.text(.5,.013,'Schematic display: metal line widths compressed; faint contours show real GDS footprints.',ha='center',fontsize=8.5,color='#56606a')
fig.savefig(STEM+'.png',dpi=240,bbox_inches='tight',facecolor='white')
fig.savefig(STEM+'.svg',bbox_inches='tight',facecolor='white')

