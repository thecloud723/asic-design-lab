from pathlib import Path
import csv,collections,gzip, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path('icg-boundary/results')
ss=[r for r in csv.DictReader(open(P/'summary.csv')) if r['mode']=='sdf']
names=['MUX4','AO free','AO222','NOR+AO','XOR+AO']
fig,axs=plt.subplots(1,3,figsize=(17,5.3),layout='constrained')
x=range(len(ss))
def stack(ax,columns,labels,colors):
 b=np.zeros(len(ss))
 for k,l,c in zip(columns,labels,colors):
  y=np.array([float(r[k]) for r in ss]);ax.bar(x,y,bottom=b,label=l,color=c);b+=y
 for i,v in enumerate(b):ax.text(i,v+max(b)*.015,f'{v:.2f}',ha='center',fontsize=10)
 ax.set_xticks(list(x),names,rotation=25,ha='right');ax.legend(frameon=False,fontsize=9);ax.set_ylabel('Power (µW)');ax.set_ylim(0,max(b)*1.25)
stack(axs[0],['seq_uW','clock_uW','comb_uW'],['FF','CTS + ICG','Comb'],['#4677A5','#A6B6C9','#CC7A39']);axs[0].set_title('Gated full design (SDF)')
stack(axs[1],['pre_mux_ctrl_uW','post_decoder_uW','post_data_restore_uW','post_bit_select_uW','out_inv_uW'],['MUX2 + control','Post-decode','Restore d','Per-bit select','Output INV'],['#A1BFC9','#DF9B47','#9E9E9E','#4D8D8F','#97A5CA']);axs[1].set_title('Combinational breakdown (excl tiny valid INV)')
ts=list(csv.DictReader(open(P/'toggles.csv')))
v=[]
for t in [r['version'] for r in ss]:
 a=next(r for r in ts if r['version']==t and r['mode']=='sdf');z=next(r for r in ts if r['version']==t and r['mode']=='zero')
 v.append(int(a['pre_output_bit_toggle'])-int(z['pre_output_bit_toggle']))
axs[2].bar(x,v,color='#4677A5')
for i,n in enumerate(v):axs[2].text(i,n+max(v)*.02,f'{n:,}',ha='center')
axs[2].set_xticks(list(x),names,rotation=25,ha='right');axs[2].set_ylabel('Extra bit transitions');axs[2].set_title('Pre-output SDF − zero-delay');axs[2].set_ylim(0,max(v)*1.2)
fig.suptitle('coef_vld clock gating: 1 pulse per 512 cycles',fontsize=17,fontweight='bold')
fig.savefig(P/'power-breakdown.png',dpi=165);plt.close(fig)
# Actual post-route VCD, retain unmodified first 520 cycles (inc second update).
vcd=P/'gated_ao_explicit-sdf/activity.vcd'
prefix='tb_compare.dut.u_optimized.'
wanted={'tb_compare.clk':'clk','tb_compare.coef_vld':'coef_vld','tb_compare.x':'x','tb_compare.y_original':'y_mux','tb_compare.y_optimized':'y_ao',prefix+'cclk1':'cclk1',prefix+'cclk2':'cclk2',prefix+'d0_r':'d0_r',prefix+'coef_vld_r':'coef_vld_r'}
ev=collections.defaultdict(list);ids={};scopes=[];last={};t=0;rawend=260000000
with vcd.open() as f,gzip.open(P/'gated_ao_explicit-sdf-first520.vcd.gz','wt') as g:
 for line in f:
  g.write(line);w=line.split()
  if not w:continue
  if w[0]=='$scope':scopes.append(w[2])
  elif w[0]=='$upscope':scopes.pop()
  elif w[0]=='$var':
   n='.'.join(scopes+[w[4]])
   if n in wanted:ids.setdefault(w[3],[]).append(wanted[n])
  elif w[0]=='$enddefinitions':break
 assert set(sum(ids.values(),[]))==set(wanted.values()),ids
 writing=True
 for line in f:
  l=line.strip()
  if not l:continue
  if l[0]=='#':
   t=int(l[1:])
   if writing and t>rawend:g.write('#'+str(rawend)+'\n');writing=False
   if writing:g.write(line)
   continue
  if writing:g.write(line)
  if l[0]=='b':v,k=l[1:].split()
  elif l[0] in '01xz':v,k=l[0],l[1:]
  else:continue
  if k not in ids:continue
  val=None if 'x' in v or 'z' in v else int(v,2)
  for name in ids[k]:
   if name in last and last[name]==val:continue
   last[name]=val;ev[name].append((t/1e6,val))
def wave(ax,signals,start,end,scale='ps'):
 for i,s in enumerate(signals):
  offset=(len(signals)-i-1)*1.6
  a=[(t,v) for t,v in ev[s] if v is not None];before=[v for t,v in a if t<=start]
  pts=[(start,before[-1] if before else 0)]+[(t,v) for t,v in a if start<t<end];pts+=[(end,pts[-1][1])]
  maxv=max(v for t,v in pts);norm=max(maxv,1) if s in ('x','d0_r','y_mux','y_ao') else 1
  factor=1000 if scale=='ps' else 1
  ax.step([(t-start)*factor for t,v in pts],[offset+v/norm for t,v in pts],where='post',lw=1.25,color='#278A76' if s.startswith('cclk') else '#356B96')
  if s in ('x','d0_r','y_mux','y_ao'):
   for (ta,va),(tb,vb) in zip(pts,pts[1:]):
    if (tb-ta)*factor>((end-start)*factor)/22:ax.text(((ta+tb)/2-start)*factor,offset+.05,f'{va:02X}' if norm>3 else str(va),fontsize=9,ha='center',color='#5C411E')
 ax.set_yticks([(len(signals)-i-1)*1.6+.5 for i in range(len(signals))],signals);ax.set_xlim(0,(end-start)*(1000 if scale=='ps' else 1));ax.set_xlabel(f'Time from {start:.3f} ns ({scale})');ax.grid(axis='x',alpha=.25)
fig,axs=plt.subplots(2,1,figsize=(14.5,8),layout='constrained')
# Show all 32 narrow pulses in a raster-like event plot, use actual rise positions, no resampling.
for i,s in enumerate(['coef_vld','cclk1','cclk2']):
 rises=[];lastv=None
 for t,v in ev[s]:
  if lastv==0 and v==1:rises.append(t)
  lastv=v
 axs[0].vlines(rises,2-i,2-i+.6,color=['#B6762A','#278A76','#278A76'][i],lw=1.6)
 axs[0].text(8220,2-i+.25,f'{len(rises)} pulses',va='center',fontsize=10)
axs[0].set_yticks([2.3,1.3,.3],['coef_vld','ICG stage 1','ICG stage 2']);axs[0].set_xlim(0,8850);axs[0].set_xlabel('Actual event time (ns)');axs[0].set_title('Full 16,384-cycle activity: one clock pulse per coefficient update')
wave(axs[1],['clk','coef_vld','cclk1','coef_vld_r','cclk2','x','d0_r','y_mux','y_ao'],255.5,259.5,'ps');axs[1].set_title('Second coefficient update: stage 1 then stage 2, x and output clock run continuously')
fig.savefig(P/'gating-actual-waveforms.png',dpi=165);plt.close(fig)
