from pathlib import Path
import json,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyArrowPatch
D=Path(__file__).resolve().parent;figs=D/'figures';figs.mkdir(exist_ok=True)
labels=['R16','I24','P28'];names=['Ramesh 16T','Native 24T\n(3 INV total)','24T + 2 INV\n(4 INV total)'];colors=['#137c73','#436da3','#b46f53']
rs=[json.loads((D/'micro_runs'/f'{x}_tt_1fF_step0.5'/'summary.json').read_text()) for x in labels]
rows=[]
for r in rs:
 e=r['mean_energy_core_drv_total_fJ'];rows.append({'variant':r['label'],'vector_count':r['vector_count'],'transitions':r['transition_count'],'verified_stable_outputs':r['verified_stable_outputs'],'failed_outputs':len(r['failures']),'delay_arcs':r['output_delay_arcs'],'FA_count':r['fa_count'],'extra_INV_count':r['restoration_inv_count'],'sum_cell_area_um2':r['nominal_area_um2_excl_input_drivers'],'core_energy_fJ':e[0],'input_driver_energy_fJ':e[1],'total_energy_fJ':e[2],'equiv_power_uW':r['effective_power_uW'],'worst_delay_ps':r['max_delay_ps'],'p95_delay_ps':r['p95_delay_ps'],'max_slew_ps':r['max_slew_ps'],'static_glitches':r['static_glitches'],'dynamic_glitches':r['dynamic_glitches']})
with (D/'micro_summary.csv').open('w') as f:
 w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
fig,axes=plt.subplots(1,2,figsize=(10.6,5.1),layout='constrained')
for ax,negative in zip(axes,[False,True]):
 ax.set_xlim(0,10);ax.set_ylim(0,8);ax.axis('off')
 ax.set_title('Positive FA cascade' if not negative else 'Native negative-output FA cascade',fontweight='bold',fontsize=12)
 def box(x,y,w,h,label,c='#436da3',fill='#eaf2fb'):
  ax.add_patch(Rectangle((x,y),w,h,facecolor=fill,edgecolor=c,lw=1.4));ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=10,color=c)
 def arr(x,y,x2,y2,c='#365e7f'):
  ax.add_patch(FancyArrowPatch((x,y),(x2,y2),arrowstyle='-|>',mutation_scale=12,lw=1.2,color=c))
 box(1.5,6.55,3,.6,'A      B      C','#333333','#f4f4f4');arr(3.,6.55,3.,6.05)
 box(1.5,4.8,3,1.25,'FA1\n'+('SN / CON' if negative else 'S / CO'))
 arr(2.5,4.8,2.5,3.1,'#bd6543' if negative else '#137c73');ax.text(2.6,4.4,'S1N' if negative else 'S1',fontsize=9)
 arr(3.9,4.8,6.1,4.8,'#bd6543' if negative else '#137c73')
 if negative:
  box(6.1,4.45,1.1,.7,'INV','#bd6543','#fff2e9');arr(7.2,4.8,8.5,4.8,'#137c73')
 else:arr(6.1,4.8,8.5,4.8,'#137c73')
 ax.text(8.55,4.8,'C1',fontsize=11,va='center',color='#137c73')
 box(5.2,6.55,1.4,.6,'D   E','#333333','#f4f4f4')
 if negative:
  box(5.2,5.55,1.4,.55,'INV × 2','#bd6543','#fff2e9');arr(5.9,6.55,5.9,6.1,'#bd6543');arr(5.9,5.55,4.2,3.1,'#bd6543')
 else:arr(5.9,6.55,4.2,3.1)
 box(1.5,1.85,3,1.25,'FA2\n'+('SN / CON' if negative else 'S / CO'))
 arr(2.4,1.85,2.4,.9,'#137c73');arr(3.6,1.85,3.6,.9,'#137c73')
 ax.text(2.4,.55,'S',ha='center',fontsize=11,color='#137c73');ax.text(3.6,.55,'C2',ha='center',fontsize=11,color='#137c73')
 ax.text(5.0,2.45,'3 INV total' if negative else '0 extra INV for 16T\n4 extra INV for 24T+2INV',fontsize=9,va='center')
 ax.text(5.0,.9,'Same function:\nA+B+C+D+E = S+2C1+2C2',fontsize=9,va='center')
fig.suptitle('Exact 5:3 two-level compressor — polarity restoration is counted only where needed',fontsize=13,fontweight='bold');fig.savefig(figs/'micro_topology.png',dpi=180);plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(10.6,7.4),layout='constrained');x=np.arange(3);w=.33
E=np.array([r['mean_energy_core_drv_total_fJ'] for r in rs]);ax=axes[0,0];ax.bar(x,E[:,0],.58,color='#436da3',label='Cell VDD');ax.bar(x,E[:,1],.58,bottom=E[:,0],color='#a1c3d7',label='Input sources + physical drivers');ax.legend(fontsize=8);ax.set(ylabel='fJ / vector transition',title='Total source/driver energy')
for i,v in enumerate(E[:,2]):ax.text(i,v,f'{v:.3f}',ha='center',fontsize=9)
ax=axes[0,1];a=[r['max_delay_ps'] for r in rs];b=[r['max_slew_ps'] for r in rs];ax.bar(x-w/2,a,w,color='#bd6543',label='Worst delay');ax.bar(x+w/2,b,w,color='#d6a27e',label='Slowest 10–90% slew');ax.legend(fontsize=8);ax.set(ylabel='ps',title='End-to-end timing and slew')
for i,v in enumerate(a):ax.text(i-w/2,v,f'{v:.1f}',ha='center',fontsize=8)
ax=axes[1,0];a=[r['nominal_area_um2_excl_input_drivers'] for r in rs];ax.bar(x,a,.53,color=colors);ax.set(ylabel='µm²',title='Nominal cell area sum (not routed die area)')
for i,v in enumerate(a):ax.text(i,v,f'{v:.4f}',ha='center',fontsize=9)
ax=axes[1,1];ax.set(xlim=(-.5,2.5),ylim=(0,52),title='Stable-pin checks (48 each, all passed)',ylabel='Count');ax.bar(x,[r['verified_stable_outputs'] for r in rs],.5,color=colors);ax.text(1,28,'0 failures / 0 half-VDD glitches\nfor the chosen stimulus',ha='center',fontsize=9,color='#fff',bbox=dict(fc='#263a46',boxstyle='round,pad=.3'))
for ax in axes.ravel():ax.grid(axis='y',alpha=.23);ax.set_axisbelow(True);ax.set_xticks(x,names,fontsize=8.5)
fig.suptitle('ASAP7 actual cell PEX, ideal inter-cell connections · TT 0.7V / 25°C\n1 fF per output, 16 input vectors, 15 transitions × 400 ps, identical 2Fin input drivers',fontsize=12,fontweight='bold');fig.savefig(figs/'micro_comparison.png',dpi=180);plt.close(fig)
fig,axes=plt.subplots(1,3,figsize=(11,3.8),layout='constrained',sharey=True)
for i,r in enumerate(rs):
 p=np.genfromtxt(D/'micro_runs'/f'{r["label"]}_tt_1fF_step0.5'/'example_wave.csv',delimiter=',',names=True)
 for ax,n in zip(axes,['s','c1','c2']):ax.plot(p['time_ps']-12.5,p[n],color=colors[i],label=names[i].replace('\n',' '));ax.set_title(n.upper());ax.axhline(.35,color='#666',ls=':',lw=.8);ax.set(xlabel='ps from input 50%',xlim=(-10,225));ax.grid(alpha=.2)
axes[0].set_ylabel('Output (V)');axes[1].legend(fontsize=7,loc='lower right');fig.suptitle('Measured waveforms, 00000 → 11111',fontweight='bold',fontsize=12);fig.savefig(figs/'micro_wave.png',dpi=180);plt.close(fig)
