from pathlib import Path
import csv,collections,re,math,json
P=Path('results')
allrows=list(csv.DictReader(open('../dut-scope/results/scope-instances.csv')))
out=[];counts=[];pulses=[];cov=[];togs=[]
for trace in ('original','full'):
 for mode in ('zero','sdf'):
  d=P/(trace+'-'+mode)
  vs=[('gated_mux4','u_original'),('gated_ao_free','u_optimized')]
  names={'tb_compare.clk':('TB','root','-','-'),'tb_compare.coef_vld':('TB','valid','-','-'),'tb_compare.x':('TB','x','-','-'),'tb_compare.sel':('TB','sel','-','-')}
  for top,scope in vs:
   rows=[r for r in allrows if r['version']==top and r['mode']==mode]
   old={r['instance']:r for r in rows}
   log=(d/(top+'-power.log')).read_text()
   data={m[4].replace(chr(92),''):[float(x)*1e6 for x in m[:4]] for m in re.findall(r'(?m)^ +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +(\S+) *$',log) if m[4].replace(chr(92),'') in old}
   assert data.keys()==old.keys(),(top,mode,data.keys()-old.keys(),old.keys()-data.keys())
   sums=collections.Counter();gs=collections.Counter()
   for n,r in old.items():
    p=data[n][-1];sums[r['scope']]+=p;gs[r['group']]+=p
    counts.append([trace,mode,top,n,r['cell'],r['scope'],r['group'],*data[n]])
   dut=sum(v for k,v in sums.items() if k.startswith('dut_'))
   ann=int(re.search(r'Annotated (\d+) pin activities',log)[1]);un=int(re.search(r'unannotated\s+(\d+)',log)[1])
   out.append([trace,mode,top,dut,sums['dut_comb'],sums['dut_ff'],sums['dut_icg'],sums['dut_cts'],gs['post_decode'],gs['post_bit_select'],gs['post_data_restore'],sums['shared_cts'],sum(sums.values()),ann,un])
   if trace=='original':
    ref=sum(float(r['total_uW']) for r in rows if r['scope'].startswith('dut_'));assert abs(ref-dut)<.0001,(ref,dut)
   prefix='tb_compare.dut.'+scope+'.'
   for r in rows:
    g,n=r['group'],r['instance']
    if g.startswith('ff') or g=='valid_ff':
     names[prefix+n+'.CLK']=(top,g,n,'CLK')
    elif g=='icg':names[prefix+n+'.GCLK']=(top,g,n,'GCLK')
   names[prefix+'dut_y']=(top,'pre_out','-','-')
   names['tb_compare.y_'+('original' if top=='gated_mux4' else 'optimized')]=(top,'reg_out','-','-')
  ids={};hier=[];last={};tog=collections.Counter();rise=collections.Counter();hit=set();samples=[];time=0
  with (d/'activity.vcd').open() as f:
   for line in f:
    w=line.split()
    if not w:continue
    if w[0]=='$scope':hier.append(w[2].replace(chr(92),''))
    elif w[0]=='$upscope':hier.pop()
    elif w[0]=='$var':
     n='.'.join(hier+[w[4].replace(chr(92),'')])
     if n in names:ids.setdefault(w[3],[]).append(names[n]);hit.add(n)
    elif w[0]=='$enddefinitions':break
   assert set(names)==hit,(set(names)-hit)
   state={}
   for line in f:
    l=line.strip()
    if not l:continue
    if l[0]=='#':
     time=int(l[1:]);continue
    if l[0]=='b':v,k=l[1:].split()
    elif l[0] in '01xz':v,k=l[0],l[1:]
    else:continue
    if k not in ids:continue
    v=None if 'x' in v or 'z' in v else int(v,2);o=last.get(k)
    if v==o:continue
    for key in ids[k]:
     state[key]=v
     if o is not None and v is not None:
      tog[key]+=(v^o).bit_count()
      if o==0 and v==1:
       rise[key]+=1
       if key==('TB','root','-','-'):
        samples.append((time,state.get(('TB','x','-','-')),state.get(('TB','sel','-','-'))))
    last[k]=v
  # initial posedge occurs before first step, two final flush cycles ignored
  samples=samples[1:16385];assert len(samples)==16384 and all(x is not None and s is not None for t,x,s in samples)
  pairs=collections.Counter((s,x0,x) for (_,x0,_),(_,x,s) in zip(samples,samples[1:]))
  for s in [0,1]:
   for x0 in range(4):
    for x in range(4):cov.append([trace,mode,s,x0,x,pairs[s,x0,x]])
  for top,scope in vs:
   rows=[r for r in allrows if r['version']==top and r['mode']==mode]
   targets={(r['instance'],'CLK') for r in rows if r['scope']=='dut_ff' and r['group']!='valid_ff'} | {(r['instance'],'GCLK') for r in rows if r['group']=='icg'}
   for key,n in rise.items():
    if key[0]==top and (key[2],key[3]) in targets:pulses.append([trace,mode,top,key[1],key[2],key[3],n])
   assert all(rise[k]==32 for k in names.values() if k[0]==top and (k[2],k[3]) in targets)
   togs.append([trace,mode,top,tog[top,'pre_out','-','-'],tog[top,'reg_out','-','-'],len(targets),32])
for file,h,r in [
('replay-power.csv','trace,mode,version,dut_uW,comb_uW,ff_uW,icg_uW,dut_cts_uW,decoder_uW,select_uW,restore_uW,shared_cts_uW,fixture_uW,annotated,unannotated',out),
('replay-instances.csv','trace,mode,version,instance,cell,scope,group,internal_uW,switching_uW,leakage_uW,total_uW',counts),
('transition-coverage.csv','trace,mode,sign_at_destination,prev_x,next_x,count',cov),
('clock-pulses.csv','trace,mode,version,group,instance,pin,rising_edges',pulses),
('toggles.csv','trace,mode,version,pre_output_bit_toggles,registered_output_bit_toggles,gated_clocks_checked,rising_edges',togs)]:
 with (P/file).open('w') as f:w=csv.writer(f);w.writerow(h.split(','));w.writerows(r)
for row in out:print(row)
