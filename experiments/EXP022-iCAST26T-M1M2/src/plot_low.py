import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json,csv,glob
from pathlib import Path
import numpy as np
R=Path(__file__).parent;out=R/'results';out.mkdir(exist_ok=True)
names=[('YANG26_FIX324-tt-0.7V-driver-1fF-euler.json','18-site\nV2a',18,0.314928,'M2–M5'),('YANG26_LOW324-tt-0.7V-driver-1fF-euler.json','26-site\nV3 trial',26,.454896,'M1/M2 6 geom DRC'),('YANG26_V3_30-tt-0.7V-driver-1fF-euler.json','30-site\nV3',30,.52488,'M1/M2, interior 0'),('YANG26_V3_TAP30-tt-0.7V-driver-1fF-euler.json','30-site+tap\nV3',30,.52488,'M1/M2, DRC0')]
rows=[]
for f,n,s,a,note in names:
 d=json.load(open(R/f));rows.append(dict(name=n.replace('\n',' '),sites=s,area_um2=a,energy_fJ=d['total_energy_fJ']['DUT_plus_input'],delay_ps=d['all']['max_delay_ps'],slew_ps=d['all']['max_slew_ps'],glitches=d['glitches_count'],sample_count=d['samples'],failure_count=d['failure_count'],arcs=d['arcs'],note=note))
with open(out/'measurements.csv','w')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
fig,ax=plt.subplots(1,3,figsize=(12,4.1),layout='constrained')
colors=['#66788a','#c79b49','#236c90','#217c65']
ticks=[n for _,n,_,_,_ in names]
for a,k,title,unit in zip(ax,['area_um2','energy_fJ','delay_ps'],['Nominal cell area','RC energy per transition','Worst delay'],['µm²','fJ','ps']):
 vals=[r[k]for r in rows];bars=a.bar(ticks,vals,color=colors);a.bar_label(bars,fmt='%.3f' if k!='delay_ps' else '%.2f',padding=2,fontsize=9);a.set_title(title);a.set_ylabel(unit);a.set_ylim(0,max(vals)*1.2);a.grid(axis='y',alpha=.18)
fig.suptitle('26T FA, ASAP7 TT 0.7V / 1 fF / same Euler transitions\nV3 strictly forbids inside-cell M3+; tap area excluded in bars')
fig.savefig(out/'RC-comparison.png',dpi=170);plt.close(fig)
fig,ax=plt.subplots(2,1,figsize=(9,5),sharex=True,layout='constrained')
for f,n,color in [(names[0][0],names[0][1],colors[0]),(names[2][0],names[2][1],colors[2]),(names[3][0],names[3][1],colors[3])]:
 a=np.loadtxt(R/(f.replace('.json','_waveform.csv')),delimiter=',',skiprows=1)
 for q,j in zip(ax,(4,5)):q.plot(a[:,0],a[:,j],label=n.replace('\n',' '),color=color,linestyle='--' if 'tap' in n else '-')
for q,title in zip(ax,['Sum','Carry']):q.set_ylabel(title+' (V)');q.grid(alpha=.18);q.legend(loc='best')
ax[1].set_xlabel('Time relative to input step (ps)')
fig.suptitle('Actual RC transient — same input excitation (000→010)')
fig.savefig(out/'RC-waveforms.png',dpi=170);plt.close(fig)
# Collect completed corner/load runs; do not infer unfinished results.
all_rows=[]
for f in sorted(R.glob('YANG26_V3*.json')):
 d=json.load(open(f));all_rows.append(dict(name=d['label'],corner=d['corner'],load_fF=d['load_fF'],delay_ps=d['all']['max_delay_ps'],energy_fJ=d['total_energy_fJ']['DUT_plus_input'],slew_ps=d['all']['max_slew_ps'],glitches=d['glitches_count'],samples=d['samples'],failures=d['failure_count']))
with open(out/'pvt_load.csv','w')as f:w=csv.DictWriter(f,fieldnames=list(all_rows[0]));w.writeheader();w.writerows(all_rows)
