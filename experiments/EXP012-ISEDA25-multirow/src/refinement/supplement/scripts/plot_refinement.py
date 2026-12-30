from pathlib import Path
import json,csv,itertools,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path('.');D=P/'deliver';D.mkdir(exist_ok=True)
REF=Path(__import__('os').environ.get('EXP009_POST', '.'))/'results' if __import__('os').environ.get('EXP009_POST') else P/'refs'
cases=[
 ('EXP006 old A', REF/'fa16_A-tt-1fF-buffered.json', .23328,9, .8498,93),
 ('EXP009 new16T',REF/'fa16_fixed-tt-1fF-buffered.json',.23328,2,.8417,76),
 ('9-site before',P/'results/v9s1000390o0f0p100r0m2e14.5-tt-1fF-buffered.json',.209952,21,1.011,89),
 ('10-site before',P/'results/v10s1301917o0f0p80r0m2e14.5_mrsoft-tt-1fF-buffered.json',.23328,15,.9397,102),
 ('10-site refined',P/'results/v10s6100000o0f0p80r0m2e14.5_fixed-tt-1fF-buffered.json',.23328,9,.9356,102)
]
rows=[]
for name,jpath,area,drc,C,r in cases:
 j=json.load(open(jpath));rows.append(dict(name=name,area_um2=area,drc_markers=drc,wire_C_fF=C,wire_R_count=r,delay_ps=j['all']['max_ps'],slew_ps=j['all']['max_slew_ps'],energy_total_fJ=j['mean_energy_vdd_input_total_fJ'][2],energy_cell_fJ=j['mean_energy_vdd_input_total_fJ'][0],energy_inputs_fJ=j['mean_energy_vdd_input_total_fJ'][1],sample_count=j['checked_samples'],failures=len(j['failures']),arcs=j['output_delay_arcs'],glitches=len(j['glitches_gt_halfvdd'])))
with (D/'ISEDA25-refinement-data.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
names=[x['name'].replace(' ','\n',1) for x in rows]
fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for ax,key,ttl,fmt in zip(axes.flat,['drc_markers','wire_C_fF','energy_total_fJ','delay_ps'],['DRC including tap markers','Extracted wire capacitance (fF)','Driver + FA energy (fJ/transition)','Worst source-to-output delay (ps)'],['.0f','.3f','.3f','.2f']):
 vals=[x[key] for x in rows];bars=ax.bar(names,vals,color=['#7D96AE','#478D64','#BAC3CE','#839FB4','#E39035']);ax.bar_label(bars,labels=[format(v,fmt) for v in vals],padding=3,fontsize=9);ax.set_ylim(0,max(vals)*1.2);ax.set_title(ttl);ax.tick_params(axis='x',labelsize=9);ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.20)
fig.suptitle('ASAP7 16T: DRC-aware route refinement with matched extracted-RC SPICE\nTT 0.7 V, 25°C, 1 fF per output, identical driver, 56 transitions / 112 stable checks',fontsize=13)
fig.savefig(D/'ISEDA25-refinement-comparison.png',dpi=160);plt.close(fig)
best=json.load(open(cases[-1][1]));arc=max(best['delays'],key=lambda r:r['delay_ps'])
states=list(itertools.product([0,1],repeat=3));edges=[(a,b) for a,b in itertools.product(states,repeat=2) if a!=b]
pair=(tuple(arc['from']),tuple(arc['to']));ii=edges.index(pair);win=(2*ii+1)*300
fig,ax=plt.subplots(figsize=(8,4),layout='constrained');csvrows=[]
for name,stem,color in [('10-site before','v10s1301917o0f0p80r0m2e14.5_mrsoft','#486891'),('10-site refined','v10s6100000o0f0p80r0m2e14.5_fixed','#E39035')]:
 arr=np.loadtxt(P/f'sim/{stem}-tt-1fF-buffered.dat',skiprows=1); t=arr[:,0]*1e12-win
 m=(t>=-30)&(t<=180);x=t[m];y=arr[m,4 if arc['out']=='S' else 5]
 ax.plot(x,y,label=name,linewidth=2,color=color)
 csvrows.extend([(name,arc['out'],str(pair),xx,yy) for xx,yy in zip(x,y)])
ax.axhline(.35,color='gray',lw=1,ls=':');ax.legend();ax.set(xlabel='Time from input transition (ps)',ylabel='Output voltage (V)',title=f"Refined worst arc: {arc['out']}, {pair[0]} → {pair[1]}");ax.grid(alpha=.14)
fig.savefig(D/'ISEDA25-refinement-waveform.png',dpi=160)
with (D/'ISEDA25-waveform-data.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['case','output','input_transition','time_ps','voltage_V']);w.writerows(csvrows)
print(json.dumps(rows,indent=2));print('arc',arc)
