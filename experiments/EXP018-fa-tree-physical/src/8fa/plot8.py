from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
D=Path(__file__).parent
names=['R16','I24'];fig,axs=plt.subplots(1,2,figsize=(8,3))
for i,(key,title) in enumerate([('mean_energy_core_drv_total_fJ','Energy (fJ/transition)'),('max_delay_ps','Worst delay (ps)')]):
 actual=[];base=([4.527278,7.432] if i==0 else [99.769,77.165])
 for k in names:
  d=json.loads((D/'tree8_runs'/f'{k}_tt_1fF_step0.5'/'summary.json').read_text());v=d[key];actual.append(v[-1] if isinstance(v,list) else v)
 x=np.arange(2);axs[i].bar(x-.18,base,.34,label='EXP016 ideal wires',color='#9cb4c1');axs[i].bar(x+.18,actual,.34,label='EXP018 actual RC',color='#325b77');axs[i].set_xticks(x,names);axs[i].set_ylabel(title);axs[i].legend(fontsize=8,frameon=False);axs[i].spines[['right','top']].set_visible(False)
 for j,v in enumerate(actual):axs[i].text(j+.18,v,f'{v:.2f}',ha='center',va='bottom',fontsize=8)
fig.tight_layout();fig.savefig(D/'comparison8.png',dpi=180);plt.close(fig)
fig,axs=plt.subplots(3,1,figsize=(8,5),sharex=True)
for k,co in zip(names,['#ce6a23','#3579b0']):
 d=np.genfromtxt(D/'tree8_runs'/f'{k}_tt_1fF_step0.5'/'example_wave.csv',delimiter=',',names=True)
 for ax,n in zip(axs,['u1','v1','u4']):ax.plot(d['time_ps'],d[n],label=k,color=co,lw=1.25);ax.axhline(.35,ls=':',lw=.5,c='gray');ax.set_ylabel(n+' (V)');ax.set_xlim(-10,220)
axs[0].legend(frameon=False);axs[-1].set_xlabel('time relative to example transition (ps)');fig.tight_layout();fig.savefig(D/'waveform8.png',dpi=160)
