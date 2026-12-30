from pathlib import Path
import json,numpy as np,itertools
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
labels=['isscc12t_normal_rc_best','isscc12t_normal_rc_tap','fa16_fixed','fa24_75t','std75t','isscc12t_normal_restored']
names=['12T RC','12T + tap RC','16T RC','24T SN/CON RC','24T+2INV RC','14T prelayout\nS inverted']
data=[]
for x,n in zip(labels,names):
 f=p/'results'/f'{x}-tt-1fF-buffered-gray8.json'
 if not f.is_file():continue
 d=json.load(open(f));r=np.loadtxt(p/'sim'/f'{x}-tt-1fF-buffered-gray8.dat',skiprows=1);seq=[tuple(map(int,x)) for x in ("000","001","011","010","110","111","101","100","000")]
 fs=0
 for i,w in enumerate(seq):
  q=r[np.argmin(abs(r[:,0]*1e12-((i+1)*300-20))),4:6];e=[sum(w)%2,int(sum(w)>=2)]
  if x=='fa24_75t':e=[1-u for u in e]
  if 'restored' in x:e=[1-e[0],e[1]]
  fs+=int(np.any((q>.35)!=e))
 data.append((n,x,len(d['failures']),fs,d['all']['max_ps'],d['mean_energy_vdd_input_total_fJ'][2],d['all']['max_slew_ps'],d['output_delay_arcs']))
print(data)
fig,ax=plt.subplots(1,3,figsize=(12,4.6))
labs=[d[0] for d in data];cols=['#dc7c71' if d[2] else ('#777777' if 'prelayout' in d[0] else '#3679ad') for d in data]
for a,col,title,unit in zip(ax,[4,5,2],['Worst 50% delay','Total source energy','Strict swing failures'],['ps','fJ / conversion','of 9 stable samples']):
 ys=[d[col] for d in data];xs=np.arange(len(data));a.bar(xs,ys,color=cols);a.set_xticks(xs,labs,rotation=45,ha='right');a.set_title(title);a.set_ylabel(unit)
 for k,v in enumerate(ys):a.text(k,v+(max(ys) or 1)*.025,f'{v:.2f}' if col!=2 else str(v),ha='center',va='bottom',fontsize=8)
 a.set_ylim(0,max(ys)*1.18+1e-6);a.grid(axis='y',alpha=.2)
fig.suptitle('Equal 8 Gray transitions, TT 0.7V, 1fF each output, actual front drivers\nRed = strict swing failed; gray = prelayout only, not comparable RC PPA')
fig.tight_layout();fig.savefig(p/'figures/12T-short-rc-comparison.png',dpi=180,bbox_inches='tight')
json.dump(data,open(p/'results/gray8_summary.json','w'),indent=2)
