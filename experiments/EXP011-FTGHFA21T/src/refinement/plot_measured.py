import json,csv,itertools,pathlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parent
records=[('Raw 24T','fa24_75t',.20412,'negative'),('24T + 2INV','std75t',.29160,'positive'),('Ramesh 16T','fa16_fixed',.23328,'positive'),('FTGHFA 21T','ftghfa21',.303264,'positive')]
data=[]
for name,label,area,pol in records:
 p=ROOT/'post/results'/f'{label}-tt-1fF-buffered.json'
 if not p.exists():p=ROOT/'post/reference'/p.name
 r=json.load(open(p))
 data.append(dict(name=name,label=label,polarity=pol,area_um2=area,total_fJ=r['mean_energy_vdd_input_total_fJ'][-1],FA_fJ=r['mean_energy_vdd_input_total_fJ'][0],driver_fJ=r['mean_energy_vdd_input_total_fJ'][1],delay_ps=r['all']['max_ps'],slew_ps=r['all']['max_slew_ps'],glitches=len(r['glitches_gt_halfvdd']),checked=r['checked_samples'],failures=len(r['failures']),result_file=str(p.relative_to(ROOT))))
with (ROOT/'figures/postRC_1fF.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
colors=['#73879f','#425e9b','#57966e','#cf833d']
fig,ax=plt.subplots(2,2,figsize=(12,7.3)); labels=[d['name'] for d in data]
for a,metric,title in zip(ax.flat,['total_fJ','delay_ps','area_um2','slew_ps'],['Total energy (fJ / transition)','Worst end-to-end delay (ps)','Nominal cell area (µm²)','Worst output slew (ps)']):
 vs=[d[metric] for d in data];b=a.bar(labels,vs,color=colors)
 a.set_title(title,fontweight='bold'); a.grid(axis='y',alpha=.22);a.set_axisbelow(True);a.tick_params(axis='x',labelsize=9)
 a.bar_label(b,labels=[f'{v:.4f}' if metric=='area_um2' else f'{v:.3f}' if metric=='total_fJ' else f'{v:.2f}' for v in vs],padding=2,fontsize=9)
 a.set_ylim(0,max(vs)*1.23)
fig.suptitle('ASAP7 extracted-RC FA comparison | actual two-inverter input drivers',fontsize=16,fontweight='bold')
fig.text(.5,.013,'TT RVT 0.7 V, 25°C, each S/CO load 1 fF, 56 directed transitions; raw 24T has inverted outputs, 3Fin vs 2Fin. 21T layout is not DRC-clean.',ha='center',fontsize=9)
fig.tight_layout(rect=[0,.035,1,.93]);fig.savefig(ROOT/'figures/postRC_1fF.png',dpi=155)
r=json.load(open(ROOT/'post/results/ftghfa21-tt-1fF-buffered.json'))
x=np.loadtxt(ROOT/'post/sim/ftghfa21-tt-1fF-buffered.dat',skiprows=1);x[:,0]*=1e12
states=list(itertools.product((0,1),repeat=3));edges=[(a,b) for a,b in itertools.product(states,repeat=2) if a!=b]
g=r['glitches_gt_halfvdd'][0];a,b=tuple(g[0]),tuple(g[1]); i=edges.index((a,b));tt=(2*i+1)*300;v=x[(x[:,0]>tt-40)&(x[:,0]<tt+200)];v[:,0]-=tt
np.savetxt(ROOT/'figures/FTGHFA21-glitch-wave.csv',v[:,[0,11,12,13,4,5]],delimiter=',',header='time_ps,A_actual_V,B_actual_V,CI_actual_V,S_V,CO_V',comments='')
fig,ax=plt.subplots(2,1,figsize=(9,5.4),sharex=True)
for n,col,color in [('A',11,'#73879f'),('B',12,'#cf833d'),('CI',13,'#57966e')]: ax[0].plot(v[:,0],v[:,col],label=n,color=color)
ax[1].plot(v[:,0],v[:,4],label='S',color='#425e9b');ax[1].plot(v[:,0],v[:,5],label='CO',color='#be4529');ax[1].axhline(.35,ls='--',color='#777',label='0.5VDD')
for a0 in ax:a0.legend(loc='upper right');a0.grid(alpha=.2);a0.set_ylabel('Voltage [V]')
ax[1].set_xlabel('Relative to launch [ps]');fig.suptitle('Real PEX waveform: 000 → 010, CO should remain 0',fontweight='bold')
fig.tight_layout();fig.savefig(ROOT/'figures/FTGHFA21-glitch.png',dpi=175)
