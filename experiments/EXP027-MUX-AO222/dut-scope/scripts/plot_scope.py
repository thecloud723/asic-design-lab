import csv
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent.parent/'results'
r=[x for x in csv.DictReader(open(p/'scope-summary.csv')) if x['mode']=='sdf']
names=['MUX4','Free OAI222','Explicit AO222','NOR decoder','XOR decoder']
x=np.arange(len(r))
fig,axs=plt.subplots(1,2,figsize=(12,4.9),gridspec_kw={'width_ratios':[1.2,1]})
def stacked(ax,cols,labels,colors):
 b=np.zeros(len(r))
 for col,l,c in zip(cols,labels,colors):
  y=np.array([float(q[col]) for q in r]);ax.bar(x,y,bottom=b,label=l,color=c,width=.65);b+=y
 for i,t in enumerate(b):ax.text(i,t+.35,f'{t:.2f}',ha='center',fontsize=10,fontweight='bold')
 ax.set_xticks(x,names,rotation=20,ha='right');ax.set_ylabel('Power (µW)');ax.set_ylim(0,max(b)*1.36);ax.grid(axis='y',alpha=.18);ax.legend(frameon=False,fontsize=8)
stacked(axs[0],['dut_comb_uW','dut_ff_uW','dut_icg_uW','dut_cts_uW'],['DUT logic','DUT registers','DUT ICG','DUT-only CTS'],['#4B81B0','#79B5A0','#EDAE63','#9E86BB'])
axs[0].set_title('DUT only (excludes test boundary FFs)')
stacked(axs[1],['dut_total_uW','wrapper_total_uW','shared_cts_uW'],['DUT','Test wrapper','Shared CTS'],['#4B81B0','#BAC5D1','#E0A96D'])
axs[1].set_title('Full fixture reconciliation')
fig.suptitle('ASAP7 TT / 500 ps — routed SDF, 16,384 cycles, 32 coefficient updates',fontsize=12)
fig.tight_layout();fig.savefig(p/'power-scope.png',dpi=160,bbox_inches='tight')
