from pathlib import Path
import csv,collections,gzip,re, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path('correct-boundary/results')
ss=[r for r in csv.DictReader(open(P/'summary.csv')) if r['mode']=='sdf']
names=['MUX4','AO free','AO222','NOR2+AO','XOR+AO']
fig,axs=plt.subplots(1,3,figsize=(17,5.5),layout='constrained')
x=range(len(ss))
def stack(ax,columns,labels,colors):
 b=np.zeros(len(ss))
 for k,l,c in zip(columns,labels,colors):
  y=np.array([float(r[k]) for r in ss]);ax.bar(x,y,bottom=b,label=l,color=c);b+=y
 for i,v in enumerate(b):ax.text(i,v+max(b)*.015,f'{v:.2f}',ha='center',fontsize=10)
 ax.set_xticks(list(x),names,rotation=25,ha='right');ax.legend(frameon=False,fontsize=9);ax.set_ylabel('Power (µW)');ax.set_ylim(0,max(b)*1.22)
stack(axs[0],['seq_uW','clock_uW','comb_uW'],['FF','CTS','Comb'],['#4677A5','#A6B6C9','#CC7A39']);axs[0].set_title('Full design (SDF)')
stack(axs[1],['pre_mux_ctrl_uW','post_decoder_uW','post_data_restore_uW','post_bit_select_uW','out_inv_uW'],['MUX2 + control','Post-decode','Restore d','Per-bit selection','Output INV'],['#A1BFC9','#DF9B47','#9E9E9E','#4D8D8F','#97A5CA']);axs[1].set_title('Combinational breakdown')
ts=list(csv.DictReader(open(P/'toggles.csv')))
v=[]
for top in [r['version'] for r in ss]:
 a=next(r for r in ts if r['version']==top and r['mode']=='sdf');z=next(r for r in ts if r['version']==top and r['mode']=='zero')
 v.append(int(a['pre_output_bit_toggle'])-int(z['pre_output_bit_toggle']))
axs[2].bar(x,v,color='#4677A5')
for i,n in enumerate(v):axs[2].text(i,n+max(v)*.02,f'{n:,}',ha='center')
axs[2].set_xticks(list(x),names,rotation=25,ha='right');axs[2].set_ylabel('Extra bit transitions');axs[2].set_title('Pre-output SDF minus zero-delay');axs[2].set_ylim(0,max(v)*1.18)
fig.suptitle('Corrected pipeline: MUX2 → register → MUX4 / AO222',fontsize=17,fontweight='bold')
fig.savefig(P/'power-breakdown.png',dpi=180);plt.close(fig)
# extract first 32 cycles raw VCD and an actual glitch episode across all variants
base='tb_compare.dut.'
def extract(path,out,end=16000000):
 scopes=[];ids={};last={};ev=collections.defaultdict(list);t=0
 wanted={'tb_compare.clk':'clk','tb_compare.x':'x','tb_compare.sel':'sel','tb_compare.y_original':'y_orig','tb_compare.y_optimized':'y_opt',base+'u_original.mux_out':'mux',base+'u_optimized.ao_out':'ao',base+'u_optimized.xp':'xp'}
 with path.open() as f,gzip.open(out,'wt') as g:
  for line in f:
   g.write(line)
   w=line.split()
   if not w:continue
   if w[0]=='$scope':scopes.append(w[2])
   elif w[0]=='$upscope':scopes.pop()
   elif w[0]=='$var':
    n='.'.join(scopes+[w[4]])
    if n in wanted:ids.setdefault(w[3],[]).append(wanted[n])
   elif w[0]=='$enddefinitions':break
  for line in f:
   l=line.strip()
   if not l:continue
   if l[0]=='#':
    t=int(l[1:])
    if t>end:
     g.write('#'+str(end)+'\n');break
    g.write(line);continue
   g.write(line)
   if l[0]=='b':v,k=l[1:].split()
   elif l[0] in '01xz':v,k=l[0],l[1:]
   else:continue
   if k not in ids:continue
   v=None if 'x' in v or 'z' in v else int(v,2)
   for n in ids[k]:
    if n not in last or last[n]!=v:ev[n].append((t/1000,v));last[n]=v
 return ev
evs={}
for top in [r['version'] for r in ss][1:]:
 for mode in ('zero','sdf'):
  evs[top,mode]=extract(P/(top+'-'+mode)/'activity.vcd',P/(top+'-'+mode+'-first32.vcd.gz'))
# find original same-bit pulse at 4–15ns, <200ps, both endpoints same
ev=evs['pipe_ao_explicit','sdf']['mux'];candidates=[]
for bit in range(8):
 e=[];prev=None
 for t,v in ev:
  if v is None:continue
  b=(v>>bit)&1
  if b!=prev:e.append((t,b));prev=b
 for i in range(1,len(e)-1):
  t,b=e[i];end,c=e[i+1];dur=end-t
  if 4000<t<14500 and 10<dur<200 and e[i-1][1]==c:candidates.append((dur,t,bit))
# choose longest clear pulse and display 1.5ns window around it
dur,t,bit=max(candidates)
start=(int(t//500)-1)*500;end=start+1500
series=[('clk','clk',evs['pipe_ao_explicit','sdf']),('MUX4 zero','mux',evs['pipe_ao_explicit','zero']),('MUX4 SDF','mux',evs['pipe_ao_explicit','sdf'])]
for name,top in zip(names[1:],[r['version'] for r in ss][1:]):series.append((name+' SDF','ao',evs[top,'sdf']))
series.append(('Registered outputs (MUX)','y_orig',evs['pipe_ao_explicit','sdf']))
def find_steps(events,key):
 a=[]
 for tt,v in events[key]:
  if v is None:continue
  b=v if key=='clk' else (v>>bit)&1
  if not a or b!=a[-1][1]:a.append((tt,b))
 before=[v for tt,v in a if tt<=start]
 sel=[(start,before[-1] if before else 0)]+[(tt,v) for tt,v in a if start<tt<end]
 return sel+[(end,sel[-1][1])]
fig,ax=plt.subplots(figsize=(14,5.6),layout='constrained')
for i,(label,key,events) in enumerate(series):
 offset=(len(series)-i-1)*1.5
 pts=find_steps(events,key)
 ax.step([a[0] for a in pts],[a[1]*.9+offset for a in pts],where='post',lw=1.8,color='#B34A3A' if label=='MUX4 SDF' else '#356B96')
ax.axvspan(t,t+dur,alpha=.16,color='#D34A3A',label=f'Original SDF pulse {dur:.1f}ps')
ax.set_yticks([(len(series)-i-1)*1.5+.45 for i in range(len(series))],[s[0] for s in series]);ax.set_xlim(start,end);ax.set_xlabel('Time (ps)');ax.grid(axis='x',alpha=.3);ax.legend(loc='upper right');ax.set_title(f'Actual VCD events, pre-output bit {bit} and captured output (TT)');fig.savefig(P/'waveform-actual.png',dpi=180)
print('pulse',bit,t,dur,'window',start,end)
