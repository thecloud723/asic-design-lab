import csv,collections,json,pathlib
P=pathlib.Path('correct-boundary/results')
rs=list(csv.DictReader(open(P/'instances.csv')))
variants=['pipe_ao_free','pipe_ao_explicit','pipe_ao_nor','pipe_ao_xor']
out=[]
for top in variants:
 for mode in ('zero','sdf'):
  # count data FF QN flips by actual per-instance path
  names={}
  for t,scope in [('pipe_mux4','u_original'),(top,'u_optimized')]:
   prefix='tb_compare.dut.'+scope+'.'
   for r in rs:
    if r['version']==t and r['mode']==mode and r['group']=='ff2_coeff':
     names[prefix+r['instance']+'.QN']=(t,'coeff_ff')
   for sig,group in [('mux_out' if t=='pipe_mux4' else 'ao_out','pre_output'),('xp','xp')]:
    names[prefix+sig]=(t,group)
   names['tb_compare.y_'+('original' if t=='pipe_mux4' else 'optimized')]=(t,'registered_output')
  ids={};scopes=[];t=0;last={};tog=collections.Counter();hit=set();vcd=P/(top+'-'+mode)/'activity.vcd'
  with vcd.open() as f:
   for line in f:
    w=line.split()
    if not w:continue
    if w[0]=='$scope':scopes.append(w[2].replace(chr(92),''))
    elif w[0]=='$upscope':scopes.pop()
    elif w[0]=='$var':
     name='.'.join(scopes+[w[4].replace(chr(92),'')])
     if name in names:ids.setdefault(w[3],[]).append(names[name]);hit.add(name)
    elif w[0]=='$enddefinitions':break
   for line in f:
    l=line.strip()
    if not l:continue
    if l[0]=='#':continue
    if l[0]=='b':v,k=l[1:].split()
    elif l[0] in '01xz':v,k=l[0],l[1:]
    else:continue
    if k not in ids:continue
    v=None if 'x' in v or 'z' in v else int(v,2)
    old=last.get(k)
    if v==old:continue
    if old is not None and v is not None:
     for g in ids[k]:tog[g]+=(v^old).bit_count()
    last[k]=v
  for t in ('pipe_mux4',top):
   assert sum(n.endswith('.QN') and names[n][0]==t for n in hit)==(32 if t=='pipe_mux4' else 24),(t,hit)
   assert any(names[n]==(t,'pre_output') for n in hit)
   row=[t,top,mode,tog[t,'pre_output'],tog[t,'registered_output'],tog[t,'coeff_ff'],tog[t,'xp'] if any(names[n]==(t,'xp') for n in hit) else '']
   out.append(row);print(row,flush=True)
with open(P/'toggles.csv','w') as f:
 w=csv.writer(f);w.writerow(['version','paired_with','mode','pre_output_bit_toggle','registered_output_bit_toggle','coeff_ff_qn_bit_toggle','xp_bit_toggle']);w.writerows(out)
