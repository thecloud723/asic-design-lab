from pathlib import Path
import itertools,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
p=Path(__file__).resolve().parent
states=list(itertools.product([0,1],repeat=3));edges=[(a,b) for a,b in itertools.product(states,repeat=2) if a!=b];seq=[x for pair in edges for x in pair]
fig,axs=plt.subplots(2,1,figsize=(10,7),sharex=True)
rows=[]
for index,(label,desc) in enumerate([('isscc12t_normal','12T regular A/B'),('isscc12t_inv','12T complement A/B')]):
 j=json.load(open(p/'results'/f'{label}-tt-1fF-buffered.json'))
 a=np.loadtxt(p/'sim'/f'{label}-tt-1fF-buffered.dat',skiprows=1);t=a[:,0]*1e12
 groups={}
 for i,x in enumerate(seq):
  k=np.argmin(abs(t-((i+1)*300-20)));groups.setdefault(x,[]).append(a[k,4:6])
 ax=axs[index];fails50=0
 for ix,(word,vals) in enumerate(groups.items()):
  vals=np.asarray(vals);expect=[sum(word)%2,int(sum(word)>=2)]
  fails50+=sum(np.any((vals>.35)!=expect,axis=1))
  for k,offset,color,name in [(0,-.14,'#1f77b4','S'),(1,.14,'#ff7f0e','CO')]:
   low,hi=vals.min(0)[k],vals.max(0)[k];mean=vals[:,k].mean()
   ax.errorbar(ix+offset,mean,yerr=[[mean-low],[hi-mean]],fmt='o',color=color,ms=5,capsize=3)
   ax.plot(ix+offset,0.7*expect[k],marker='x',color=color,ms=9)
  rows.append(dict(label=label,inputs=''.join(map(str,word)),gold_s=expect[0],gold_co=expect[1],min_s_V=float(vals.min(0)[0]),max_s_V=float(vals.max(0)[0]),min_co_V=float(vals.min(0)[1]),max_co_V=float(vals.max(0)[1])))
 ax.axhspan(.07,.63,color='#f0c5c5',alpha=.4)
 ax.axhline(.35,color='#666',ls='--',lw=.8)
 ax.axhline(.07,color='#b43e3e',lw=.7);ax.axhline(.63,color='#b43e3e',lw=.7)
 ax.set_ylim(-.04,.80);ax.set_ylabel('Stable output voltage (V)')
 ax.set_title(f'{desc}: strict swing fails {len(j["failures"])}/112; logic threshold fails {fails50}/112')
 ax.grid(axis='x',alpha=.15)
axs[-1].set_xticks(range(8),[''.join(map(str,s)) for s in states]);axs[-1].set_xlabel('Logical inputs A B CI (7 repeats per edge family)')
legend=[Line2D([0],[0],marker='o',color='#1f77b4',label='S measured range'),Line2D([0],[0],marker='o',color='#ff7f0e',label='CO measured range'),Line2D([0],[0],marker='x',color='#555',label='Ideal value',ls='None')]
fig.legend(handles=legend,loc='upper center',ncol=3,bbox_to_anchor=(.5,.98),frameon=False)
fig.suptitle('ISSCC 2022 12T FA reconstructed in ASAP7: 0.7V TT, 1fF, actual 2Fin drivers',y=1.015)
fig.tight_layout(rect=(0,0,1,.94))
fig.savefig(p/'figures/12T-swing-envelope.png',dpi=180,bbox_inches='tight')
json.dump(rows,open(p/'results/swing_summary.json','w'),indent=2)
