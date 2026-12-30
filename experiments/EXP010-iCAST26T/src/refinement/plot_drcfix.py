from pathlib import Path
import json,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
def j(label,corner='tt',load=1):
 f=R/(f'{label}-{corner}-0.7V-driver-{load:g}fF-euler.json')
 if not f.exists(): f=R/'results'/f.name
 return json.load(open(f))
runs=[j('YANG26_RC324'),j('YANG26_FIX324'),j('YANG26_TAP324')]
labels=['Original 9T','Re-route 9T','With 2-site TAP']
colors=['#95A5A6','#246B92','#0A9070']
fig,ax=plt.subplots(2,3,figsize=(12,6.5),facecolor='white',layout='constrained')
for k,(field,title,fmt) in enumerate([
(lambda d:d['all']['max_delay_ps'],'Worst delay (ps)','%.2f'),
(lambda d:d['total_energy_fJ']['DUT_plus_input'],'Total energy (fJ/transition)','%.4f'),
(lambda d:d['all']['max_slew_ps'],'Slowest output transition (ps)','%.2f')]):
 a=ax[0,k]; vals=[field(r)for r in runs]
 a.bar(range(3),vals,color=colors,width=.58)
 for i,v in enumerate(vals):a.text(i,v*1.025,fmt%v,ha='center',va='bottom',fontsize=9)
 a.set_xticks(range(3),labels,fontsize=9,rotation=12,ha='right');a.set_title(title,weight='bold',fontsize=11);a.set_ylim(0,max(vals)*1.18);a.grid(axis='y',alpha=.2);a.spines[['right','top']].set_visible(False)
a=ax[1,0];a.bar(np.arange(3),[1,0,0],color='#B44D3F',label='Internal geometry');a.bar(np.arange(3),[2,2,0],bottom=[1,0,0],color='#B9C3CD',label='Tap-context');a.set_xticks(range(3),labels,fontsize=9,rotation=12,ha='right');a.set_title('Independent open-deck DRC',weight='bold',fontsize=11);a.set_ylim(0,3.8);a.legend(fontsize=8);a.grid(axis='y',alpha=.2);a.spines[['right','top']].set_visible(False)
x=[.5,1,2]; rs=[j('YANG26_FIX324',load=k)for k in x]
for a,field,title in [(ax[1,1],lambda d:d['all']['max_delay_ps'],'9T re-route: delay vs load'),(ax[1,2],lambda d:d['total_energy_fJ']['DUT_plus_input'],'9T re-route: energy vs load')]:
 vals=[field(r)for r in rs];a.plot(x,vals,marker='o',color=colors[1],lw=2)
 for i,v in zip(x,vals):a.annotate(f'{v:.3f}',(i,v),xytext=(0,6),textcoords='offset points',ha='center',fontsize=9)
 a.set_xlabel('Load per output (fF)',fontsize=10);a.set_title(title,weight='bold',fontsize=11);a.set_ylabel('ps' if a is ax[1,1] else 'fJ/transition');a.grid(alpha=.2);a.spines[['right','top']].set_visible(False);a.margins(.15)
fig.suptitle('iCAST 26T adaptation • 9T 18-site fixed-footprint DRC repair',fontsize=15,weight='bold')
fig.savefig(R/'figures/iCAST2025-9T-fixed-RC.png',dpi=200)
with open(R/'drcfix_measurements.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['label','corner','load_fF','sample_count','failure_count','arcs','delay_ps','slew_ps','dut_fJ','input_driver_fJ','total_fJ','glitches'])
 for p in sorted(R.glob('YANG26*euler.json')):
  d=json.load(open(p));e=d['total_energy_fJ'];w.writerow([d['label'],d['corner'],d['load_fF'],d['samples'],d['failure_count'],d['arcs'],d['all']['max_delay_ps'],d['all']['max_slew_ps'],e['DUT_VDD'],e['driver_and_input'],e['DUT_plus_input'],d['glitches_count']])
