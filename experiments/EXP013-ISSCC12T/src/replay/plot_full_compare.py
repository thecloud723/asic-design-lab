from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
base=p/'reference'
items=[('12T+tap RC','isscc12t_normal_rc_tap',p/'results','gear-singlethread'),('16T RC','fa16_fixed',base,'gear'),('24T SN/CON RC','fa24_75t',base,'gear'),('24T+2INV RC','std75t',base,'gear'),('14T regular pre','isscc12t_normal_restored',p/'results','gear-singlethread'),('14T comp-in pre','isscc12t_inv_restored',p/'results','gear-singlethread')]
rows=[]
for n,k,d,tag in items:
 r=json.load(open(d/f'{k}-tt-1fF-buffered-{tag}.json'));rows.append((n,len(r['failures']),r['all']['max_ps'],r['mean_energy_vdd_input_total_fJ'][2],r['all']['max_slew_ps'],len(r['glitches_gt_halfvdd'])))
fig,ax=plt.subplots(1,3,figsize=(12,4.8));labels=[r[0] for r in rows];colors=['#dc7c71' if r[1] else '#888888' if 'pre' in r[0] else '#3679ad' for r in rows]
for a,k,title,unit in zip(ax,[2,3,1],['Worst 50% delay','All-source energy','Strict swing failures'],['ps','fJ/transition','of 112 settled samples']):
 vals=[r[k] for r in rows];xs=np.arange(len(rows));a.bar(xs,vals,color=colors)
 a.set_xticks(xs,labels,rotation=45,ha='right');a.set_title(title);a.set_ylabel(unit);a.set_ylim(0,max(vals)*1.18+1e-9);a.grid(axis='y',alpha=.18)
 for i,v in enumerate(vals):a.text(i,v+max(vals)*.025,f'{v:.2f}' if k!=1 else str(v),ha='center',fontsize=8)
fig.suptitle('All 56 directed transitions, TT 0.7V, 1fF per output, actual drivers\n12T is not full swing (red); 14T gray is schematic-only, inverted S')
fig.tight_layout();fig.savefig(p/'figures/12T-full-rc-comparison.png',dpi=180,bbox_inches='tight')
json.dump(rows,open(p/'results/full56_summary.json','w'),indent=2)
print(rows)
