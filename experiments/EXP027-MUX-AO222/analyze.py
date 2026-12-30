import re, json, csv, pathlib, collections
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path('results')
def parse(path, wanted):
    lookup={}; widths={}; scopes=[]; series=collections.defaultdict(list); t=0
    with open(path) as f:
        for line in f:
            l=line.strip().split()
            if not l: continue
            if l[0]=='$scope': scopes.append(l[2])
            elif l[0]=='$upscope': scopes.pop()
            elif l[0]=='$var':
                name='.'.join(scopes+[l[4]])
                if name in wanted: lookup.setdefault(l[3],[]).append(name); widths[name]=int(l[2])
            elif l[0]=='$enddefinitions': break
        for line in f:
            l=line.strip()
            if not l: continue
            if l[0]=='#': t=int(l[1:]); continue
            if l[0] in 'bB':
                val,ident=l[1:].split()
            elif l[0] in '01xXzZ':
                val,ident=l[0],l[1:]
            else: continue
            for name in lookup.get(ident,[]):
                value=None if any(ch in 'xXzZ' for ch in val) else int(val,2)
                if not series[name] or series[name][-1][1]!=value: series[name].append((t,value))
    return series,widths
prefix='tb_compare'; dut=prefix+'.dut.'
sig=['clk','sel','x','c','c2','c3','nc','nc2','nc3','y_original','y_optimized']
wanted=[prefix+'.'+s for s in sig]+[dut+'u_original.'+s for s in ['d0','d1','d2','d3','mux_out']]+[dut+'u_optimized.'+s for s in ['d0','d1','d2','xp','ao_out']]
series,widths=parse(P/'rtl-activity.vcd',set(wanted))
# Count only known-to-known transitions, including VCD time-zero initialization exclusion.
with open(P/'rtl-toggle.csv','w') as f:
 w=csv.writer(f);w.writerow(['signal','bits','bit_transitions','per_bit_per_cycle'])
 for name in wanted:
  v=series[name]; n=sum((a^b).bit_count() for (_,a),(_,b) in zip(v,v[1:]) if a is not None and b is not None)
  w.writerow([name,widths[name],n,n/widths[name]/16384])
# Plot an actual detailed window near the first coefficient/sign update.
def draw_window(lo,hi, outfile):
 labels=['clk','sel','x','C','2C','3C','-C','-2C','-3C','xp','MUX4 output','AO output','registered original','registered optimized']
 names=[prefix+'.'+s for s in sig[:9]]+[dut+'u_optimized.xp',dut+'u_original.mux_out',dut+'u_optimized.ao_out',prefix+'.y_original',prefix+'.y_optimized']
 fig,axs=plt.subplots(len(names),1,figsize=(15,8.5),sharex=True,gridspec_kw={'hspace':0.06})
 for ax,name,label in zip(axs,names,labels):
  vals=series[name]; prev=next((v for t,v in reversed(vals) if t<=lo),None)
  points=[(lo,prev)]+[(t,v) for t,v in vals if lo<t<hi]+[(hi,next((v for t,v in reversed(vals) if t<hi),None))]
  if widths[name]==1:
   ax.step([t/1000 for t,v in points],[float('nan') if v is None else v for t,v in points],where='post',color='#286b92',linewidth=1.3);ax.set_ylim(-.2,1.2)
  else:
   for (t,v),(t2,_) in zip(points,points[1:]):
    if t2<=t:continue
    ax.add_patch(plt.Rectangle((t/1000,.15),(t2-t)/1000,.7,facecolor='#e4f1fa' if 'optimized' not in name else '#e0f2e8',edgecolor='#517a8b',lw=.6))
    if (t2-t)/(hi-lo)>.025:
     txt='X' if v is None else (f'{v:03b}' if label=='xp' else (str(v-256 if v>=128 and widths[name]==8 else v)))
     ax.text((t+t2)/2000,.5,txt,ha='center',va='center',fontsize=8)
   ax.set_ylim(0,1)
  ax.set_ylabel(label,rotation=0,ha='right',va='center',labelpad=13,fontsize=9)
  ax.set_yticks([]);ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='x',alpha=.2)
 axs[-1].set_xlim(lo/1000,hi/1000);axs[-1].set_xlabel('Simulation time (ns)')
 fig.suptitle('Icarus Verilog actual RTL VCD | detailed view at coefficient update',fontsize=16,fontweight='bold')
 fig.subplots_adjust(left=.15,right=.98,top=.92,bottom=.07);fig.savefig(P/outfile,dpi=170);plt.close(fig)
draw_window(253000,260000,'rtl-vcd-detail.png')
# Long-scale sample values (C, sel) demonstrate coefficient updates.
fig,axs=plt.subplots(3,1,figsize=(12,5),sharex=True)
for ax,name in zip(axs,['c','sel','x']):
 v=series[prefix+'.'+name]
 pts=[(t/1000,(val-256 if name=='c' and val is not None and val>=128 else val)) for t,val in v if val is not None]
 if name=='x': 
  # Show representative density via 512-cycle bins rather than obscure all high-frequency transitions.
  ts=np.array([t for t,_ in pts]); bins=np.arange(0,8193,256); counts=np.histogram(ts,bins)[0];ax.bar(bins[:-1],counts,width=250,color='#2c758e');ax.set_ylabel('x changes / 512 cycles')
 else:
  ax.step([t for t,_ in pts],[val for _,val in pts],where='post',color='#286b92');ax.set_ylabel(name)
 ax.grid(alpha=.2)
axs[-1].set_xlabel('Simulation time (ns)');fig.suptitle('16,384-cycle actual VCD | coefficient held for 512 cycles');fig.tight_layout();fig.savefig(P/'rtl-vcd-overview.png',dpi=160)
# Aggregate results from actual tool output
area={}
for p in pathlib.Path('env/platforms/asap7/lib/NLDM').glob('*.lib'):
 for m in re.finditer(r'cell\s*\(\s*([^)]*)\)\s*\{(.*?)(?=\n\s*cell\s*\(|\Z)',p.read_text(),re.S):
  a=re.search(r'\barea\s*:\s*([.\d]+)',m.group(2))
  if a: area[m.group(1).strip('" ')]=float(a.group(1))
with open(P/'summary.csv','w') as f,open(P/'cell-count.csv','w') as g:
 w=csv.writer(f);wc=csv.writer(g);w.writerow(['top','total_cells','ff_cells','comb_cells','area_um2','comb_area_um2','WNS_ps','TNS_ps','total_uW','comb_uW','seq_uW','comb_internal_uW','comb_switch_uW','annotated_pins']);wc.writerow(['top','type','count','area_um2'])
 for top in ['mux4_original','ao222_optimized','ao222_explicit']:
  j=json.load(open(P/f'{top}-mapped.json'))['modules'][top];c=collections.Counter(v['type'] for v in j['cells'].values());ff=sum(v for k,v in c.items() if 'DFF' in k)
  for k,v in c.items():wc.writerow([top,k,v,v*area[k]])
  sta=(P/f'{top}-sta.log').read_text();pwr=(P/f'{top}-power.log').read_text()
  match=lambda regex,s:float(re.search(regex,s).group(1))
  row=lambda n:[float(x)*1e6 for x in re.search(r'^'+n+r'\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)',pwr,re.M).groups()]
  w.writerow([top,sum(c.values()),ff,sum(c.values())-ff,round(sum(area[k]*v for k,v in c.items()),6),round(sum(area[k]*v for k,v in c.items() if 'DFF' not in k),6),match(r'worst slack max\s+([-\d.]+)',sta),match(r'tns max\s+([-\d.]+)',sta),row('Total')[3],row('Combinational')[3],row('Sequential')[3],row('Combinational')[0],row('Combinational')[1],int(match(r'Annotated (\d+) pin',pwr))])
