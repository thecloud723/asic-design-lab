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
 n=k+'_TREE'; p=D/(n+'.gds'); a=db.Layout();a.read(str(p));c=a.top_cell();b=c.bbox(); z=a.dbu
 x1,y1,x2,y2=[v*z for v in (b.left,b.bottom,b.right,b.top)]
 v=lay.LayoutView();v.load_layout(str(p),False);v.load_layer_props(str(LYP));v.max_hier()
 w=1700; h=int(w*(y2-y1+.08)/(x2-x1+.08))
 v.save_image_with_options(str(D/(k+'-native.png')),w,h,1,1,1,db.DBox(x1-.04,y1-.04,x2+.04,y2+.04),False)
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
 meta=json.loads((D/(n+'_placement.json')).read_text())
 for name,x,y in meta['instances']:
  wid=648 if k=='R16' else (756 if name.startswith('FA') else 162 if name.startswith('INV') else 108)
  hei=432 if k=='R16' else 270
  ax.add_patch(Rectangle((x/1000,y/1000),wid/1000,hei/1000,fill=False,ls='--',lw=.6,edgecolor='#333'))
  ax.text((x+wid/2)/1000,(y+hei+10)/1000,'16T+tap' if k=='R16' else name.split('_')[0],fontsize=7,ha='center')
 ax.set_xlim(x1-.04,x2+.035);ax.set_ylim(y1-.035,y2+.05);ax.set_xlabel('µm');ax.set_ylabel('µm');ax.set_title(n+' — geometry-derived, display-only thin metal')
 ax.legend(handles=[Rectangle((0,0),1,1,color=colors[j],label='M'+str([19,20,30,40,50].index(j)+1)) for j in [19,20,30,40,50]],loc='upper center',bbox_to_anchor=(.5,-.15),ncol=5,frameon=False)
 fig.savefig(D/(k+'-thin.png'),dpi=180,bbox_inches='tight');plt.close(fig)
 # extract per-neighbor net PEX caps and series segment resistor sum (NOT end-to-end equivalent)
 ns=meta['route_nets']
 data={s:dict(ns[s],cap_fF=0,ground_cap_fF=0,n_res=0,res_sum_ohm=0) for s in ns}
 for line in (D/(n+'_PROBE-pex.sp')).read_text().splitlines():
  w=line.split()
  if len(w)!=4:continue
  a,b=w[1].split('.')[0],w[2].split('.')[0]
  if w[0].startswith('Cp'):
   for s in ns:
    if (a==s) != (b==s):
     data[s]['cap_fF']+=float(w[3])*1e15
     if (b if a==s else a) in ('VSS','VSUB','VDD'):data[s]['ground_cap_fF']+=float(w[3])*1e15
  if w[0].startswith('Rw') and a==b and a in ns:
   data[a]['n_res']+=1;data[a]['res_sum_ohm']+=float(w[3])
 (D/(k+'-per-net-rc.json')).write_text(json.dumps(data,indent=2))
print("rendered")
fig,axs=plt.subplots(1,2,figsize=(8,3))
names=['R16','I24']
for i,(key,title) in enumerate([('mean_energy_core_drv_total_fJ','Energy (fJ/transition)'),('max_delay_ps','Worst delay (ps)')]):
 actual=[];base=([1.502749572,2.137761] if i==0 else [101.927464,76.497])
 for k in names:
  d=json.loads((D/'micro_runs'/f'{k}_tt_1fF_step0.5'/'summary.json').read_text());v=d[key];actual.append(v[-1] if isinstance(v,list) else v)
 x=np.arange(2);axs[i].bar(x-.19,base,.36,label='EXP016 ideal wires',color='#9cb4c1');axs[i].bar(x+.19,actual,.36,label='EXP018 actual RC',color='#325b77');axs[i].set_xticks(x,names);axs[i].set_ylabel(title);axs[i].legend(fontsize=7,frameon=False);axs[i].spines[['right','top']].set_visible(False)
 for j,v in enumerate(actual):axs[i].text(j+.19,v,f'{v:.2f}',ha='center',va='bottom',fontsize=8)
fig.tight_layout();fig.savefig(D/'comparison.png',dpi=180);plt.close(fig)
fig,axs=plt.subplots(3,1,figsize=(8,5),sharex=True)
for k,co in zip(names,['#ce6a23','#3579b0']):
 d=np.genfromtxt(D/'micro_runs'/f'{k}_tt_1fF_step0.5'/'example_wave.csv',delimiter=',',names=True)
 for ax,n in zip(axs,['s','c1','c2']):ax.plot(d['time_ps'],d[n],label=k,color=co,lw=1.25);ax.axhline(.35,ls=':',lw=.5,c='gray');ax.set_ylabel(n+' (V)');ax.set_xlim(-10,220)
axs[0].legend(frameon=False);axs[-1].set_xlabel('time relative to example transition (ps)');fig.tight_layout();fig.savefig(D/'waveform.png',dpi=160)
