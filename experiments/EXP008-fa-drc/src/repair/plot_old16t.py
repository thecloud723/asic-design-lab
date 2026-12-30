from pathlib import Path
import json,csv
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path('post/results');o=Path('figures')
rows=[]
for f in sorted(p.glob('*.json')):
 d=json.loads(f.read_text())
 e=d['mean_energy_vdd_input_total_fJ']
 rows.append(dict(label=d['label'],corner=d['corner'],load_fF=d['load_fF'],delay_ps=d['all']['max_ps'],slew_ps=d['all']['max_slew_ps'],vdd_fJ=e[0],drive_input_fJ=e[1],total_fJ=e[2],avg_window_uW=e[2]/.3,glitches=len(d['glitches_gt_halfvdd']),stable_checked=d['checked_samples'],fails=len(d['failures']),arcs=d['output_delay_arcs']))
with open(o/'Old16T-RC-results.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
data=[next(d for d in rows if d['label']==x and d['corner']=='tt' and d['load_fF']==1) for x in ['fa16_A','fix02','tap_fix02','fa16_fixed','fa24_75t','std75t']]
labels=['Old 16T\nA','Repaired\nold 16T','Tap fixture\n(old 16T)','Ramesh\n16T','24T\n(inverted)','24T+2INV']
colors=['#aeb6bd','#d43831','#f5aaa1','#2b83ba','#999199','#a67e3d'];x=np.arange(len(labels))
fig,axs=plt.subplots(1,3,figsize=(15,4.6),layout='constrained')
fig.suptitle('Matched post-layout RC | 0.7 V TT, 1 fF/output, 20 ps input slew, actual 2-fin drivers',fontsize=14)
for ax,key,title in zip(axs,['total_fJ','delay_ps','slew_ps'],['Energy incl. front-end supply (fJ)','Worst delay (ps)','Worst output slew (ps)']):
 vals=[d[key] for d in data]
 ax.bar(x,vals,color=colors);ax.set_xticks(x,labels,fontsize=9);ax.set_title(title);ax.grid(axis='y',alpha=.25);ax.set_axisbelow(True);ax.set_ylim(0,max(vals)*1.19)
 for i,v in enumerate(vals): ax.text(i,v+max(vals)*.025,f'{v:.3f}' if key=='total_fJ' else f'{v:.1f}',ha='center',fontsize=10)
fig.savefig(o/'Old16T-RC-comparison.png',dpi=180)
df=sorted([r for r in rows if r['label']=='fix02' and r['corner']=='tt'],key=lambda r:r['load_fF'])
fig,axs=plt.subplots(1,3,figsize=(12.2,3.8),layout='constrained')
fig.suptitle('Repaired old 16T: extracted RC with actual front-end drivers',fontsize=14)
for ax,k,title in zip(axs,['total_fJ','delay_ps','slew_ps'],['Total energy (fJ)','Worst delay (ps)','Worst slew (ps)']):
 for d in [df]:
  ax.plot([r['load_fF'] for r in d],[r[k] for r in d],color='#d43831',marker='o',lw=2.2)
  for r in d:ax.annotate(f'{r[k]:.3f}' if k=='total_fJ' else f'{r[k]:.1f}',(r['load_fF'],r[k]),textcoords='offset points',xytext=(0,8),ha='center')
 ax.set_xlabel('Load per output (fF)');ax.set_title(title);ax.grid(alpha=.25);ax.margins(.15,.22)
fig.savefig(o/'Old16T-load-sweep.png',dpi=180)
print(*rows,sep='\n')
