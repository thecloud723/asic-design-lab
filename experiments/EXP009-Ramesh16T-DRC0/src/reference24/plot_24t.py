from pathlib import Path
import json, csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
r=Path('results');o=Path('supplement');o.mkdir(exist_ok=True)
names={'fa24_75t':'Native 24T (SN/CON)','std75t':'24T + 2 INV (S/C)','fa16_fixed':'New 16T (S/C)','fa24_6t_xact':'6T native 24T*','std6txact_gear':'6T 24T + 2 INV*'}
colors={'fa24_75t':'#7b8791','std75t':'#3b789a','fa16_fixed':'#df7c39','fa24_6t_xact':'#7c649b','std6txact_gear':'#5d8c7a'}
area={'fa24_75t':.20412,'std75t':.29160,'fa16_fixed':.23328,'fa24_6t_xact':.163296,'std6txact_gear':.23328}
rows=[]
for p in sorted(r.glob('*-tt-*fF*.json')):
 d=json.load(open(p))
 if d['label'] not in names or not ('output_polarity' in d):continue
 rows.append({'label':d['label'],'output':d['output_polarity'],'load_fF':d['load_fF'],'mode':'buffered' if 'buffered' in p.stem else 'ideal','integration':'gear' if 'gear' in p.stem else 'default','area_um2':area[d['label']],'fin':2 if d['label'] in ['fa16_fixed','fa24_6t_xact','std6txact_gear'] else 3,'samples':d['checked_samples'],'failures':len(d['failures']),'arcs':d['output_delay_arcs'],'max_delay_ps':d['all']['max_ps'],'avg_delay_ps':d['all']['avg_ps'],'max_slew_ps':d['all']['max_slew_ps'],'cell_vdd_fJ':d['mean_energy_vdd_input_total_fJ'][0],'driver_input_fJ':d['mean_energy_vdd_input_total_fJ'][1],'total_fJ':d['mean_energy_vdd_input_total_fJ'][2],'equiv_uW':d['mean_energy_vdd_input_total_fJ'][2]*1000/300,'glitches':len(d['glitches_gt_halfvdd'])})
with open(o/'fa24_comparison.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
ids=['fa24_75t','std75t','fa16_fixed'];loads=[.5,1,2]
def find(id,mode,l,intg='default'):return next(x for x in rows if x['label']==id and x['mode']==mode and x['load_fF']==l and x['integration']==intg)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
f,axs=plt.subplots(2,2,figsize=(11.8,7.4))
for j,mode in enumerate(['ideal','buffered']):
 for id in ids:
  xs=[find(id,mode,l) for l in loads]
  for i,field in enumerate(['total_fJ','max_delay_ps']):
   ax=axs[j,i];ax.plot(loads,[v[field] for v in xs],'-o',color=colors[id],label=names[id],lw=2)
   ax.set_xticks(loads);ax.set_xlabel('Output load (fF each S and C)');ax.set_ylabel('Total energy (fJ / transition)' if i==0 else 'Worst delay (ps)');ax.grid(alpha=.22);ax.set_title(('Ideal source' if mode=='ideal' else 'Actual 2Fin input drivers')+' | '+('Energy' if i==0 else 'Delay'),fontweight='bold')
f.legend(*axs[0,0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.037),ncol=3,frameon=False)
f.suptitle('FA RC post-layout | Native 24T vs 24T + 2 INV vs new 16T',fontweight='bold',fontsize=16);f.text(.5,.009,'TT RVT 0.7 V, 25 C, 56 directed transitions, 300 ps windows. 24T is inverted; 16T has 2Fin vs 3Fin library.',ha='center',fontsize=9,color='#555');f.tight_layout(rect=[0,.10,1,.94]);f.savefig(o/'FA24_load_comparison.png',dpi=180,bbox_inches='tight');plt.close(f)
f,axs=plt.subplots(1,3,figsize=(13.2,4.2));x=np.arange(3);data=[find(id,'buffered',1) for id in ids];labs=['Native\n24T (inv.)','24T+2 INV\n(pos.)','New 16T\n(pos.)']
a=axs[0];a.bar(x,[d['cell_vdd_fJ'] for d in data],color='#486e91',label='DUT VDD');a.bar(x,[d['driver_input_fJ'] for d in data],bottom=[d['cell_vdd_fJ'] for d in data],color='#b8c9d8',label='Driver + sources')
for i,z in enumerate(data):a.text(i,z['total_fJ']+.025,f"{z['total_fJ']:.3f}",ha='center',fontweight='bold');a.set_ylim(0,1.47)
a.set_title('Total energy (fJ/transition)');a.legend(loc='upper right',frameon=False,fontsize=8)
for ax,field,title in zip(axs[1:],['max_delay_ps','area_um2'],['Worst delay (ps)','Nominal cell area (um²)']):
 b=ax.bar(x,[d[field] for d in data],color=[colors[id] for id in ids],width=.68);ax.bar_label(b,fmt='%.3g',padding=3);ax.set_ylim(0,max(d[field] for d in data)*1.22);ax.set_title(title)
for ax in axs:ax.set_xticks(x,labs);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
f.suptitle('Identical input drivers and 1 fF output loads',fontsize=15,fontweight='bold');f.text(.5,.018,'7.5T library 24T is 3Fin and inverted; added INVs produce positive outputs. New 16T is 2Fin. All 112 stable checks pass.',ha='center',fontsize=9,color='#555');f.tight_layout(rect=[0,.08,1,.9]);f.savefig(o/'FA24_1fF_comparison.png',dpi=180,bbox_inches='tight');plt.close(f)
print('rows',len(rows),'failed',sum(x['failures'] for x in rows))
for x in rows:
 if x['load_fF']==1:print(x)
ids2=['fa24_6t_xact','std6txact_gear','fa16_fixed']; data=[find(id,'buffered',1,'gear') for id in ids2]
f,axs=plt.subplots(1,3,figsize=(11.5,3.8));x=np.arange(3);labs=['6T native 24T*\n(inv.)','6T 24T+2 INV*\n(pos.)','New 16T\n(pos.)']
for ax,field,title in zip(axs,['total_fJ','max_delay_ps','area_um2'],['Total energy (fJ)','Worst delay (ps)','Nominal area (um²)']):
 b=ax.bar(x,[d[field] for d in data],color=[colors[id] for id in ids2],width=.65);ax.bar_label(b,fmt='%.3g',padding=3);ax.set_ylim(0,max(d[field] for d in data)*1.24);ax.set_title(title);ax.set_xticks(x,labs);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
f.suptitle('Same 2Fin cross-reference | 1 fF, actual inputs, Gear',fontsize=15,fontweight='bold')
f.text(.5,.014,'* 6T standard FA uses official xAct3D RC; 16T uses KLayout RC. Different extraction coverage: not strict PPA comparison.',ha='center',fontsize=9,color='#555')
f.tight_layout(rect=[0,.08,1,.9]);f.savefig(o/'FA24_6T_cross_reference.png',dpi=180,bbox_inches='tight');plt.close(f)
