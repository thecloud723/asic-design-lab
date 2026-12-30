from pathlib import Path
import json,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyArrowPatch
D=Path(__file__).resolve().parent
labels=['R16','I24','P28']; names=['Ramesh 16T','Native 24T\n(pol. alternate)','24T + 2 INV\n(each stage)']; colors=['#067d74','#4169a0','#aa6651']
figs=D/'figures';figs.mkdir(exist_ok=True)
# Stable, documented circuit diagram from actual topology, not GDS.
fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
for ax,neg in zip(axes,[False,True]):
 ax.set(xlim=(-1,11),ylim=(-1.5,8));ax.axis('off')
 ax.set_title('Positive-output FA (16T or 24T + 2 INV)' if not neg else 'Native negative-output 24T: alternating polarity',fontsize=11,fontweight='bold')
 def box(x,y,w,h,label,color,fc='#ffffff'):
  ax.add_patch(Rectangle((x,y),w,h,edgecolor=color,facecolor=fc,lw=1.2));ax.text(x+w/2,y+h/2,label,va='center',ha='center',fontsize=8,color=color)
 def arr(x,y,x2,y2,c='#4e6070'):
  ax.add_patch(FancyArrowPatch((x,y),(x2,y2),arrowstyle='-|>',mutation_scale=9,lw=.9,color=c,connectionstyle='arc3,rad=0'))
 for i in range(4):
  x=i*2.65
  box(x,5.55,1.5,.65,f'A{i} B{i} C{i}', '#444444','#eeeeee');arr(x+.75,5.55,x+.75,4.9)
  box(x,4.1,1.5,.8,'FA1\n'+('SN / CON' if neg else 'S / CO'),'#4169a0','#eff5fb')
  box(x,1.55,1.5,.8,'FA2\n'+('SN / CON' if neg else 'S / CO'),'#4169a0','#eff5fb')
  arr(x+.52,4.1,x+.52,2.35,'#c15b42' if neg else '#277e79')
  if i<3:arr(x+1.08,4.1,x+2.65+.80,2.35,'#c15b42' if neg else '#277e79')
  else:
   arr(x+1.2,4.1,x+2.06,3.9,'#c15b42' if neg else '#277e79');box(x+1.7,3.3,.72,.6,'INV' if neg else 'wire','#c15b42' if neg else '#277e79');arr(x+2.06,3.3,x+2.06,2.73,'#277e79');ax.text(x+2.06,2.49,'U4',fontsize=8,ha='center')
  box(x+.88,3.1,.55,.46,f'D{i}','#555555','#eeeeee')
  if neg:
   box(x+.88,2.54,.55,.4,'INV','#c15b42');arr(x+1.15,3.1,x+1.15,2.94,'#c15b42');arr(x+1.15,2.54,x+1.15,2.35,'#c15b42')
  else:arr(x+1.15,3.1,x+1.15,2.35)
  arr(x+.45,1.55,x+.45,.74,'#277e79');arr(x+1.05,1.55,x+1.05,.74,'#277e79')
  ax.text(x+.45,.48,f'U{i}',ha='center',fontsize=8);ax.text(x+1.05,.48,f'V{i+1}',ha='center',fontsize=8)
 ax.text(0,6.65,'4 first-stage FA + 4 second-stage FA',fontsize=10,fontweight='bold')
 ax.text(0,-.45,'Physical input buffers shared across all candidates.\n'+('Four D inversions + terminal U4 restore = 5 INV, not 16.' if neg else 'Native 16T needs no restoration; composed 28T needs 16 INV.'),fontsize=8.5)
 ax.text(0,3.78,'L2 carry-in bit 0 = '+('1' if neg else '0'),fontsize=7.0,color='#555555')
fig.savefig(figs/'CSA_topology.png',dpi=180);plt.close(fig)

# matched completed results only
rs=[]
for v in labels:
 f=D/'runs'/f'{v}_tt_1fF_R0_C0_gear_uic_fast_quick_robust'/'summary.json'
 if not f.exists():raise SystemExit('Missing completed '+str(f))
 rs.append(json.loads(f.read_text()))
rows=[]
for s in rs:
 e=s['energy_mean_core_drv_total_fJ'];rows.append({'variant':s['label'],'vectors':s['vector_count'],'checks':s['static_checks'],'errors':len(s['failed_checks']),'fa_count':s['fa_count'],'restoration_inv':s['restoration_inv_count'],'core_nominal_area_um2':s['nominal_cell_area_um2_excl_input_drivers'],'core_supply_energy_fJ':e[0],'driver_input_energy_fJ':e[1],'total_energy_fJ':e[2],'mean_window_power_uW':s['effective_mean_power_uW'],'worst_delay_ps':s['delay_max_ps'],'p95_delay_ps':s['delay_p95_ps'],'max_slew_ps':s['slew_max_ps'],'static_glitch':s['glitches_static'],'dynamic_glitch':s['glitches_dynamic']})
with (D/'summary.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
fig,axes=plt.subplots(2,2,figsize=(10.6,7.3),layout='constrained');x=np.arange(3);w=.32
E=np.array([s['energy_mean_core_drv_total_fJ'] for s in rs]);
ax=axes[0,0];ax.bar(x,E[:,0],.55,label='Cell VDD',color='#4169a0');ax.bar(x,E[:,1],.55,bottom=E[:,0],label='Input sources + physical drivers',color='#98c0d6');ax.legend(fontsize=8);ax.set(ylabel='fJ / vector transition',title='All supply and source energy');
for i,v in enumerate(E[:,2]):ax.text(i,v,f'{v:.3f}',ha='center',va='bottom',fontsize=9)
ax=axes[0,1];a=[s['delay_max_ps'] for s in rs];b=[s['slew_max_ps'] for s in rs];ax.bar(x-w/2,a,w,label='Worst delay (50%)',color='#b75e3a');ax.bar(x+w/2,b,w,label='Worst 10–90% slew',color='#d8a175');ax.legend(fontsize=8);ax.set(ylabel='ps',title='End-to-end timing');
for i,v in enumerate(a):ax.text(i-w/2,v,f'{v:.1f}',ha='center',fontsize=8)
ax=axes[1,0];a=[s['nominal_cell_area_um2_excl_input_drivers'] for s in rs];ax.bar(x,a,.5,color=colors);ax.set(ylabel='µm²',title='Sum of Cell areas (without interconnect, tap, input driver)');
for i,v in enumerate(a):ax.text(i,v,f'{v:.3f}',ha='center',fontsize=9)
ax=axes[1,1];a=[s['glitches_static'] for s in rs];b=[s['glitches_dynamic'] for s in rs];ax.bar(x-w/2,a,w,label='Static-output glitch',color='#4169a0');ax.bar(x+w/2,b,w,label='Extra output crossings',color='#98c0d6');ax.legend(fontsize=8);ax.set(ylabel='Output transition events',title='Glitch count (> 0.5 VDD)');
for ax in axes.ravel():ax.set_xticks(x,names,fontsize=8.5);ax.set_axisbelow(True);ax.grid(axis='y',alpha=.2)
fig.suptitle('Two-stage carry-save compressor · ASAP7 cell PEX + ideal inter-cell wires\nTT 0.7 V / 25°C · 1 fF on each output · identical 16 vectors, 400 ps period',fontsize=12,fontweight='bold')
fig.savefig(figs/'CSA_comparison.png',dpi=180);plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(10.5,6.5),layout='constrained',sharex=True)
for k,s in enumerate(rs):
 d=D/'runs'/f'{s["label"]}_tt_1fF_R0_C0_gear_uic_fast_quick_robust'/'example_wave.csv';p=np.genfromtxt(d,delimiter=',',names=True)
 for ax,n in zip(axes.ravel(),['u0','u4','v1','v4']):
  ax.plot(p['time_ps']-12.5,p[n],label=names[k].replace('\n',' '),color=colors[k]);ax.axhline(.35,color='#555555',ls=':',lw=.7);ax.set(ylabel=n.upper()+' (V)',xlim=(-10,260));ax.grid(alpha=.2)
for ax in axes[-1,:]:ax.set_xlabel('ps from external input 50%')
axes[0,0].legend(fontsize=7,loc='best');fig.suptitle('Measured output waveforms for 0x0000 → 0xffff (same physical input drivers)',fontsize=11,fontweight='bold');fig.savefig(figs/'CSA_waveforms.png',dpi=180);plt.close(fig)
