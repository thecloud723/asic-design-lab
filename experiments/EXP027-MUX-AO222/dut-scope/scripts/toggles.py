from pathlib import Path
import csv,collections
P=Path('icg-boundary/results');rs=list(csv.DictReader(open(P/'scope-instances.csv')))
tops=['gated_ao_free','gated_ao_explicit','gated_ao_nor','gated_ao_xor']
out=[];clock_rows=[]
for top in tops:
 for mode in ('zero','sdf'):
  variants=[('gated_mux4','u_original'),(top,'u_optimized')];names={}
  for t,scope in variants:
   prefix='tb_compare.dut.'+scope+'.'
   for r in rs:
    if r['version']!=t or r['mode']!=mode:continue
    g,n=r['group'],r['instance']
    if g.startswith('ff') or g=='valid_ff':
     names[prefix+n+'.CLK']=(t,g,n,'CLK')
     if g=='ff2_coeff':names[prefix+n+'.QN']=(t,g,n,'QN')
    elif g=='icg':names[prefix+n+'.GCLK']=(t,g,n,'GCLK')
   names[prefix+'dut_y']=(t,'pre_out','-','-')
   names['tb_compare.y_'+('original' if t=='gated_mux4' else 'optimized')]=(t,'reg_out','-','-')
  names['tb_compare.clk']=('TB','root','-','-');names['tb_compare.coef_vld']=('TB','valid','-','-')
  ids={};scopes=[];last={};tog=collections.Counter();rise=collections.Counter();hit=set()
  with (P/(top+'-'+mode)/'activity.vcd').open() as f:
   for line in f:
    w=line.split()
    if not w:continue
    if w[0]=='$scope':scopes.append(w[2].replace(chr(92),''))
    elif w[0]=='$upscope':scopes.pop()
    elif w[0]=='$var':
     n='.'.join(scopes+[w[4].replace(chr(92),'')])
     if n in names:ids.setdefault(w[3],[]).append(names[n]);hit.add(n)
    elif w[0]=='$enddefinitions':break
   assert set(names)==hit,(set(names)-hit)
   for line in f:
    l=line.strip()
    if not l or l[0]=='#':continue
    if l[0]=='b':v,k=l[1:].split()
    elif l[0] in '01xz':v,k=l[0],l[1:]
    else:continue
    if k not in ids:continue
    v=None if 'x' in v or 'z' in v else int(v,2);o=last.get(k)
    if v==o:continue
    if o is not None and v is not None:
     for key in ids[k]:
      tog[key]+=(v^o).bit_count()
      if o==0 and v==1:rise[key]+=1
    last[k]=v
  for t,scope in variants:
   rows=[k for k in names.values() if k[0]==t and k[3] in ('CLK','GCLK')]
   for k in rows:clock_rows.append([t,top,mode,k[1],k[2],k[3],rise[k],tog[k]])
   # every FF2 coefficient clock and physical ICG output must see exactly 32 rising pulses
   target=[k for k in rows if k[1]=='icg' or (k[1]!='valid_ff' and any(r['version']==t and r['mode']==mode and r['instance']==k[2] and r['scope']=='dut_ff' for r in rs))]
   assert all(rise[k]==32 for k in target),[(k,rise[k]) for k in target if rise[k]!=32]
   assert rise['TB','valid','-','-']==32
   row=[t,top,mode,tog[t,'pre_out','-','-'],tog[t,'reg_out','-','-'],sum(tog[k] for k in names.values() if k[0]==t and k[3]=='QN'),len(target),32,rise['TB','root','-','-']]
   out.append(row);print(row,flush=True)
for filename,header,rows in [('toggles.csv',['version','paired_with','mode','pre_output_bit_toggle','registered_output_bit_toggle','coeff_ff2_qn_toggle','gated_metrics_checked','gated_rising_edges','root_rising_edges'],out),('clock-pulses.csv',['version','paired_with','mode','group','instance','pin','rising_edges','bit_toggle'],clock_rows)]:
 with open(P/filename,'w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
