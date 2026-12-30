import csv,json,glob,itertools
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).parent
records=[]
for f in sorted((R/'results').glob('*.json')):
 j=json.loads(f.read_text())
 records.append([f.stem,j['label'],j['corner'],j['load_fF'], 'buffered' in f.stem,len(j['failures']),j['output_delay_arcs'],j['S']['max_ps'],j['CO']['max_ps'],j['all']['max_ps'],j['all']['max_slew_ps'],*j['mean_energy_vdd_input_total_fJ'],len(j['glitches_gt_halfvdd'])])
with open(R/'EXP007_results.csv','w') as f:
 w=csv.writer(f);w.writerow(['run','cell','corner','load_each_fF','real_input_drivers','fail_count','output_arcs','S_max_ps','CO_max_ps','max_delay_ps','max_output_slew_ps','VDD_fJ','input_or_driver_fJ','total_fJ','glitch_count']);w.writerows(records)
def j(n):return json.loads((R/'results'/(n+'.json')).read_text())
labels=['std75t','std6txact','fa16_A','fa16_B','fa16_C','fa16_single']
names=['28T 7.5T\n3 Fin','28T 6T*\n2 Fin','16T A\n10 sites','16T B\n12 sites','16T C\n10 sites','16T single\n19 sites']
colors=['#526574','#8e9aa4','#ad203c','#de8962','#ddac78','#7d9bb9']
ds=[j(l+'-tt-1fF') for l in labels]
fig,ax=plt.subplots(2,2,figsize=(13,9),layout='constrained')
ix=np.arange(len(labels))
ax[0,0].bar(ix,[q['mean_energy_vdd_input_total_fJ'][0] for q in ds],color=colors,label='FA + output inverter VDD')
ax[0,0].bar(ix,[q['mean_energy_vdd_input_total_fJ'][1] for q in ds],bottom=[q['mean_energy_vdd_input_total_fJ'][0] for q in ds],color=colors,alpha=.42,label='Input-source energy')
for i,q in enumerate(ds):ax[0,0].text(i,q['mean_energy_vdd_input_total_fJ'][2]+.014,f"{q['mean_energy_vdd_input_total_fJ'][2]:.3f}",ha='center',fontsize=10)
ax[0,0].set(title='A. Energy per directed input transition (TT, 1 fF/output)',ylabel='fJ');ax[0,0].set_xticks(ix,names,fontsize=9);ax[0,0].legend(fontsize=9)
for i,l in enumerate(['std75t','fa16_A','fa16_B','fa16_single']):
 xx=[.5,1,2];yy=[j(f'{l}-tt-{v:g}fF')['all']['max_ps'] for v in xx]; sl=[j(f'{l}-tt-{v:g}fF')['all']['max_slew_ps'] for v in xx]
 col=colors[labels.index(l)];ax[0,1].plot(xx,yy,'o-',color=col,label=names[labels.index(l)].replace('\n',' '));ax[0,1].plot(xx,sl,'s--',color=col,alpha=.6)
ax[0,1].set(title='B. Load sweep: max delay (solid), max slew (dashed)',xlabel='Each output load (fF)',ylabel='ps');ax[0,1].legend(fontsize=9)
sel=['std75t','std6txact','fa16_A','fa16_B','fa16_single'];nm=['28T 7.5T','28T 6T*','16T A','16T B','16T single']
b=[j(l+'-tt-1fF-buffered') if l!='std6txact' else j('std6txact_gear-tt-1fF-buffered') for l in sel]
a=ax[1,0];ix2=np.arange(len(sel));a.bar(ix2,[q['mean_energy_vdd_input_total_fJ'][2] for q in b],color=[colors[labels.index(l)] for l in sel],alpha=.8);a.set_xticks(ix2,nm);a.set_ylabel('Total energy (fJ)');a.set_title('C. Same physical input drivers (2-inverter chain)')
a2=a.twinx();a2.plot(ix2,[q['all']['max_ps'] for q in b],'ko-',label='Worst end-to-end delay');a2.set_ylabel('Worst delay (ps)');a2.set_ylim(0,85)
for i,q in enumerate(b):a.text(i,q['mean_energy_vdd_input_total_fJ'][2]+.02,f"{q['mean_energy_vdd_input_total_fJ'][2]:.3f}",ha='center')
a2.legend(loc='lower left',fontsize=9)
# actual waveform: 000->010, expected carry remains 0, A and CI unchanged
states=list(itertools.product([0,1],repeat=3)); edges=[(a,b) for a,b in itertools.product(states,repeat=2) if a!=b]; k=edges.index(((0,0,0),(0,1,0)));start=(2*k+1)*300
a=ax[1,1]
for l in ['std75t','fa16_A','fa16_B','fa16_single']:
 dat=np.loadtxt(R/'sim'/f'{l}-tt-1fF.dat',skiprows=1)
 t=dat[:,0]*1e12-start;m=(t>=-10)&(t<=110)
 a.plot(t[m],dat[m,5],label=names[labels.index(l)].replace('\n',' '),color=colors[labels.index(l)])
a.axhline(.35,color='gray',ls=':',label='50% VDD');a.set(title='D. Actual RC waveform: 000 → 010, C expected 0',xlabel='Time from input edge (ps)',ylabel='C output (V)');a.legend(fontsize=8);a.grid(alpha=.2)
for a in ax.flat:a.spines[['top','right']].set_visible(False);a.grid(axis='y',alpha=.18)
fig.suptitle('EXP007 | 16T PTL full adder vs non-inverting 28T library composition\n*6T reference: vendor xAct3D RC; others same open KLayout RC extraction',fontsize=16,fontweight='bold')
fig.savefig(R/'EXP007_FA_RC_comparison.png',dpi=180)
