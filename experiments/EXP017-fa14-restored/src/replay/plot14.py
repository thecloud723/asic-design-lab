import json,csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path('.');O=Path('../out')
base=json.load(open('results/full56_summary.json'))
x=json.load(open('results/fa14_restored_rc_tap-tt-1fF-buffered-gear-singlethread.json'))
rows=base[:1]+[['14T SN/CO RC',len(x['failures']),x['all']['max_ps'],x['mean_energy_vdd_input_total_fJ'][-1],x['all']['max_slew_ps'],len(x['glitches_gt_halfvdd'])]]+base[1:4]
with open(O/'TT1fF.csv','w') as f:
 w=csv.writer(f);w.writerow(['candidate','strict_fail','worst_delay_ps','total_energy_fJ','max_slew_ps','glitches']);w.writerows(rows)
cols=['#bd3939','#318974','#477eab','#7a8ca0','#7a8ca0']
labels=[r[0] for r in rows]
fig,ax=plt.subplots(1,3,figsize=(11.8,4.0),layout='constrained')
for a,i,label in zip(ax,[3,2,1],['Energy per transition (fJ)','Worst 50% delay (ps)','90/10 stable errors (of 112)']):
 b=a.barh(labels,[r[i] for r in rows],color=cols);a.invert_yaxis();a.set_xlabel(label);a.grid(axis='x',alpha=.25);a.bar_label(b,fmt='%.3g',padding=3);a.margins(x=.22)
fig.suptitle('Actual cell RC, TT 0.7 V, 1 fF, matched physical input drivers and 56 transitions\nDifferent output polarity; red 12T fails strict full swing',fontsize=11)
fig.savefig(O/'figures/14T-RC-comparison.png',dpi=180)
a=np.loadtxt('sim/fa14_restored_rc_tap-tt-1fF-buffered-gear-singlethread.dat',skiprows=1);t=a[:,0]*1e12
# show 000->001 transition as actual sampled data.
m=(t>=250)&(t<=550);s=a[m];v=s[:,0]*1e12
np.savetxt(O/'14T-transition-waveform.csv',np.column_stack([v,s[:,1:6]]),delimiter=',',header='time_ps,A,B,CI,SN,CO',comments='')
fig,ax=plt.subplots(2,1,figsize=(7.4,4.4),sharex=True,layout='constrained');ax[0].plot(v,s[:,3],label='CI input');ax[0].plot(v,s[:,1],label='A');ax[0].plot(v,s[:,2],label='B');ax[0].legend();ax[0].set_ylabel('Input voltage (V)');ax[1].plot(v,s[:,4],label='SN (restored)');ax[1].plot(v,s[:,5],label='CO');ax[1].axhline(.63,color='#888',ls=':');ax[1].axhline(.07,color='#888',ls=':');ax[1].legend();ax[1].set(xlabel='Time (ps)',ylabel='Output voltage (V)');fig.suptitle('14T tap fixture extracted RC: 000 to 001, TT, 1 fF');fig.savefig(O/'figures/14T-waveform.png',dpi=180)
