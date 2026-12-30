import json,itertools
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).parent;D=R/'post/results'
names=['1992 16T A','2026 16T Ramesh','28T std 7.5T'];labels=['fa16_A','fa16_ramesh','std75t']; colors=['#758ea3','#b12540','#444d54']
def j(n,b=''):return json.load(open(D/f'{n}-tt-1fF{b}.json'))
fig,axes=plt.subplots(2,2,figsize=(13,9),layout='constrained')
x=np.arange(3);w=.34
for a,b,kind in [(axes[0,0],'','Ideal PWL'),(axes[0,1],'-buffered','Same extracted drivers')]:
 ds=[j(n,b) for n in labels]
 e=[z['mean_energy_vdd_input_total_fJ'][2] for z in ds]
 a.bar(x,e,color=colors,alpha=.85)
 for i,y in enumerate(e):a.text(i,y+.025,f'{y:.3f}',ha='center')
 a.set_title(kind+' | total energy and worst delay');a.set_xticks(x,names);a.set_ylabel('Total energy (fJ / transition)');a.set_ylim(0,max(e)*1.3);a.set_ylim(0,max(e)*1.25)
 aa=a.twinx();td=[z['all']['max_ps'] for z in ds];aa.plot(x,td,'ko-',label='Worst delay')
 for i,y in enumerate(td):aa.text(i,y+2,f'{y:.1f}ps',ha='center',fontsize=9)
 aa.set_ylim(0,max(td)*1.35);aa.set_ylabel('Worst delay (ps)');aa.grid(False)
a=axes[1,0]
for i,b in enumerate(['','-buffered']):
 ds=[j(n,b) for n in labels];g=[len(z['glitches_gt_halfvdd']) for z in ds]
 a.bar(x+(i-.5)*w,g,w,label=['Ideal PWL','Same drivers'][i],color=colors,alpha=[.95,.48][i])
 for k,q in enumerate(g):a.text(k+(i-.5)*w,q+.15,str(q),ha='center')
a.set_xticks(x,names);a.set_ylabel('Count');a.set_ylim(0,14);a.set_title('Unchanged-output excursions > 0.5×VDD');a.legend()
a=axes[1,1];states=list(itertools.product((0,1),repeat=3));edges=[(u,v) for u,v in itertools.product(states,repeat=2) if u!=v];k=edges.index(((0,0,0),(0,1,0)));start=(2*k+1)*300
for label,nm,c in zip(labels,names,colors):
 if label=='fa16_ramesh':
  d=np.loadtxt(R/'post/sim/fa16_ramesh-tt-1fF.dat',skiprows=1);t=d[:,0]*1e12-start;mask=(t>=-10)&(t<=110);d=d[mask];d[:,0]=t[mask]
  np.savetxt(R/'post/waveforms/fa16_ramesh-tt-1fF.csv',d,delimiter=',',header='relative_ps,A_V,B_V,CI_V,S_V,C_V,I_vdd_A,I_a_A,I_b_A,I_ci_A',comments='')
 else:d=np.loadtxt(R/f'post/waveforms/{label}-tt-1fF.csv',delimiter=',',skiprows=1)
 a.plot(d[:,0],d[:,5],color=c,label=nm)
a.axhline(.35,ls='--',color='gray',label='50% VDD');a.set_title('Actual RC waveform: 000 → 010, C expected 0');a.set_xlabel('Time from edge (ps)');a.set_ylabel('C output (V)');a.legend(fontsize=8)
fig.suptitle('2026 Ramesh 16T vs 1992 16T and 28T | actual open RC extraction\nTT 0.7V, 25°C, 20ps source slew, 1fF/output — 56 transitions, all stable checks pass',fontsize=17,fontweight='bold')
fig.savefig(R/'Ramesh_vs_1992_28T_RC.png',dpi=170)
