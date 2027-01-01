import csv, json, collections, re
from pathlib import Path
P=Path('icg-boundary/results')
rows=list(csv.DictReader(open(P/'instances.csv')))
sums=[];classified=[]
for (version,mode),rs in __import__('itertools').groupby(rows,lambda r:(r['version'],r['mode'])):
 rs=list(rs); cells={r['instance']:r for r in rs}; pins={n:json.loads(r['pins']) for n,r in cells.items()}
 g={n:r['group'] for n,r in cells.items()}
 x1={n for n in cells if g[n]=='ff1_ctrl' and re.fullmatch(r'x\[\d+\]',pins[n].get('D',''))}
 # Walk upstream through any combinational logic in the x alignment stage.
 drivers={p[k]:n for n,p in pins.items() for k in ('Y','QN','Q','H','L','GCLK') if k in p}
 def cone(net):
  n=drivers.get(net); 
  if n is None or g[n].startswith('ff') or g[n] in ('valid_ff','clock','icg','tie'):
   return set(),{n}
  a={n}; roots=set()
  for k,w in pins[n].items():
   if k not in ('Y','QN','Q','H','L','GCLK'):
    c,r=cone(w);a|=c;roots|=r
  return a,roots
 x2=set(); xalign=set()
 for n in cells:
  if g[n]=='ff2_ctrl':
   c,r=cone(pins[n]['D'])
   if r and r<=x1:x2.add(n);xalign|=c
 assert len(x1)==len(x2)==2,(version,x1,x2)
 assert all(g[n]=='pre_ctrl' for n in xalign),(version,xalign)
 outff={n for n in cells if g[n]=='ff_output'}
 assert len(outff)==8
 outinv={n for n in cells if g[n]=='out_inv'}
 dutff={n for n in cells if g[n].startswith('ff') or g[n]=='valid_ff'}-x1-x2-outff
 assert len(dutff)==(82 if version=='gated_mux4' else 75),(version,len(dutff))
 clock={n for n in cells if g[n]=='clock'}
 icg={n for n in cells if g[n]=='icg'}
 # Classify each clock-tree cell according to actual reachable sinks.
 # ICG clock input is a DUT sink; GCLK subtree separately traverses buffers.
 sinkmap=collections.defaultdict(set)
 for n,p in pins.items():
  for pin,net in p.items():
   if pin not in ('Y','QN','Q','H','L','GCLK'):sinkmap[net].add((n,pin))
 def owners(net,seen=None):
  seen=set() if seen is None else seen
  if net in seen:return set()
  seen.add(net); z=set()
  for n,pin in sinkmap[net]:
   if n in clock:
    outputs=[pins[n][k] for k in ('Y','QN','Q','H','L','GCLK') if k in pins[n]]
    for o in outputs:z|=owners(o,seen.copy())
   elif n in dutff or n in icg:z.add('inner')
   elif n in x1 or n in x2 or n in outff:z.add('outer')
   else: raise AssertionError(('unexpected clock sink',version,n,pin))
  return z
 clock_scope={}
 for n in clock:
  p=pins[n]
  z=set()
  for k in ('Y','QN','Q','H','L','GCLK'):
   if k in p:z|=owners(p[k])
  # CTS balancing dummy load belongs to its input branch.
  if not z and 'A' in p:z=owners(p['A'])
  clock_scope[n]='dut_cts' if z=={'inner'} else 'wrapper_cts' if z=={'outer'} else 'shared_cts'
 def scope(n):
  if n in x1|x2:return 'wrapper_x_ff'
  if n in xalign:return 'wrapper_x_align'
  if n in outff:return 'wrapper_out_ff'
  if n in outinv:return 'wrapper_out_inv'
  if n in clock:return clock_scope[n]
  if n in dutff:return 'dut_ff'
  if n in icg:return 'dut_icg'
  return 'dut_comb'
 agg=collections.defaultdict(float); cnt=collections.Counter()
 for n,r in cells.items():
  sc=scope(n); val=float(r['total_uW']);agg[sc]+=val;cnt[sc]+=1
  classified.append({**r,'scope':sc})
 dut=sum(v for k,v in agg.items() if k.startswith('dut_'));wrap=sum(v for k,v in agg.items() if k.startswith('wrapper_'));shared=agg['shared_cts']
 total=sum(agg.values());assert abs(dut+wrap+shared-total)<1e-9
 s={'version':version,'mode':mode,**{k+'_uW':agg[k] for k in ('dut_comb','dut_ff','dut_icg','dut_cts','wrapper_x_ff','wrapper_x_align','wrapper_out_ff','wrapper_out_inv','wrapper_cts','shared_cts')},'dut_total_uW':dut,'wrapper_total_uW':wrap,'total_uW':total,'dut_ff_count':len(dutff),'wrapper_ff_count':len(x1|x2|outff),'dut_cell_count':sum(v for k,v in cnt.items() if k.startswith('dut_'))}
 sums.append(s)
 if mode=='sdf':print(version,'DUT',dut,'comb',agg['dut_comb'],'FF',agg['dut_ff'],'ICG',agg['dut_icg'],'CTS',agg['dut_cts'],'outer',wrap,'shared',shared,'total',total,'clock scope',clock_scope)
for fn,data in [('scope-summary.csv',sums),('scope-instances.csv',classified)]:
 with open(P/fn,'w') as f:
  w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
