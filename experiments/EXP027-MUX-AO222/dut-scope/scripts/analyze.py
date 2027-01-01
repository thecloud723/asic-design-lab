from pathlib import Path
import re,csv,json,collections
P=Path('icg-boundary/results')
variants=['gated_mux4','gated_ao_free','gated_ao_explicit','gated_ao_nor','gated_ao_xor']
rows=[];groups=[];summ=[]
areas={}
for f in Path('env/platforms/asap7/lib/NLDM').glob('*.lib'):
 s=f.read_text()
 for m in re.finditer(r'cell\s*\(([^)]+)\)\s*\{(.*?)(?=\n\s*cell\s*\(|\Z)',s,re.S):
  a=re.search(r'\barea\s*:\s*([\d.]+)',m[2]);areas[m[1].replace('_ASAP7_75t_R','')]=float(a[1])
for top in variants:
 net=Path('pnr',top,'routed.v').read_text()
 cells={m[2].replace(chr(92),''):(m[1].replace('_ASAP7_75t_R',''),{k:v.strip() for k,v in re.findall(r'\.(\w+)\(([^()]*)\)',m[3])}) for m in re.finditer(r'(?ms)^\s*(\w+)\s+(\S+)\s*\((\s*\.\w+\(.*?\)\s*)\);',net)}
 drivers={p[key]:n for n,(c,p) in cells.items() for key in ('Y','QN','Q','H','L','GCLK') if key in p}
 ff={n for n,(c,p) in cells.items() if c.startswith('DFF')}
 clk={n for n in cells if n.startswith('clk')}
 icg={n for n,(c,p) in cells.items() if c.startswith('ICG')}
 ties={n for n,(c,p) in cells.items() if c.startswith('TIE')}
 comb=set(cells)-ff-clk-icg-ties
 outinv={n for n,(c,p) in cells.items() if n in comb and re.fullmatch(r'y\[\d+\]',p.get('Y',''))}
 outff={drivers[cells[n][1]['A']] for n in outinv}
 assert len(outff)==8 and outff<=ff
 from functools import lru_cache
 @lru_cache(None)
 def cone(w):
  n=drivers.get(w)
  if n not in comb:return frozenset(),frozenset([n if n else 'port:'+w])
  p=cells[n][1]
  c={n};r=set()
  for pin,w2 in p.items():
   if pin not in ('Y','QN','Q','H','L','GCLK'):
    c2,r2=cone(w2);c.update(c2);r.update(r2)
  return frozenset(c),frozenset(r)
 def union_cone(ws):
  c=set();r=set()
  for w in ws:
   c2,r2=cone(w);c.update(c2);r.update(r2)
  return c,r
 ff1={n for n in ff if re.fullmatch(r'(?:sel|x\[\d+\]|n?c[23]?\[\d+\])',cells[n][1]['D'])}
 validff={n for n in ff if cells[n][1]['D']=='coef_vld'}
 assert len(validff)==1
 ff2=ff-ff1-outff-validff
 assert len(ff1)==51 and len(ff2)==(34 if top=='gated_mux4' else 27),(top,len(ff1),len(ff2))
 f1ctl={n for n in ff1 if cells[n][1]['D']=='sel' or cells[n][1]['D'].startswith('x[')}
 f2ctl={n for n in ff2 if cone(cells[n][1]['D'])[1] <= f1ctl and len(cone(cells[n][1]['D'])[1])>0}
 f2data=ff2-f2ctl
 assert len(f2ctl)==(2 if top=='gated_mux4' else 3),(top,f2ctl)
 pre,pre_roots=union_cone(cells[n][1]['D'] for n in ff2)
 post,post_roots=union_cone(cells[n][1]['D'] for n in outff)
 assert pre_roots <= ff1 and post_roots <= ff2,(top,pre_roots,post_roots)
 assert not pre&post
 pre_ctl={n for n in pre if cone(cells[n][1]['Y'])[1]<=f1ctl}
 post_ctl={n for n in post if cone(cells[n][1]['Y'])[1]<=f2ctl}
 post_data_restore={n for n in post-post_ctl if cells[n][0].startswith(('INV','BUF')) and cone(cells[n][1]['Y'])[1]<=f2data}
 post_data=post-post_ctl-post_data_restore
 rest=comb-pre-post-outinv
 # remaining combinational logic restores polarity of delayed valid for ICG ENA
 assert all(cone(cells[n][1]['Y'])[1]<=validff for n in rest),rest
 print(top,'counts stage1,stage2data,stage2ctl,stage3',len(ff1),len(f2data),len(f2ctl),len(outff),'pre',len(pre), 'post',len(post), 'remaining',[(n,cells[n]) for n in rest])
 
 gmap={n:g for g,ns in [('ff1_coeff',ff1-f1ctl),('ff1_ctrl',f1ctl),('ff2_coeff',f2data),('ff2_ctrl',f2ctl),('ff_output',outff),('clock',clk),('icg',icg),('valid_ff',validff),('valid_logic',rest),('tie',ties),('pre_mux2',pre-pre_ctl),('pre_ctrl',pre_ctl),('post_decode',post_ctl),('post_data_restore',post_data_restore),('post_bit_select',post_data),('out_inv',outinv)] for n in ns}
 assert len(gmap)==len(cells)
 # stage2 data registers have been verified structurally as between pre and post cones.
 for mode in ('zero','sdf'):
  log_path=P/(('gated_ao_explicit' if top=='gated_mux4' else top)+'-'+mode)/('mux-power.log' if top=='gated_mux4' else 'power.log')
  log=log_path.read_text()
  data={m[4].replace(chr(92),''):[float(x)*1e6 for x in m[:4]] for m in re.findall(r'(?m)^ +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +(\S+) *$',log) if m[4].replace(chr(92),'') in cells}
  assert data.keys()==cells.keys(),(data.keys()-cells.keys(),cells.keys()-data.keys())
  sums=collections.defaultdict(lambda:[0]*5)
  for n,(typ,pins) in cells.items():
   g=gmap[n];v=data[n];rows.append([top,mode,g,n,typ,*v,json.dumps(pins,sort_keys=True)])
   sums[g][0]+=1
   for i,q in enumerate(v):sums[g][i+1]+=q
  comb_sum=sum(v[-1] for g,v in sums.items() if g not in ('clock','icg','valid_ff') and not g.startswith('ff'))
  comb_reported=float(re.search(r'(?m)^Combinational\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)',log)[4])*1e6
  assert abs(comb_sum-comb_reported)<.0001,(top,mode,comb_sum,comb_reported)
  for g,v in sorted(sums.items()):groups.append([top,mode,g,*v])
  val=lambda *gs:sum(sums[g][-1] for g in gs)
  sta=Path('pnr',top+'.log').read_text()
  wns=float(re.findall(r'worst slack max\s+([\d.-]+)',sta)[-1]);hold=float(re.findall(r'worst slack min\s+([\d.-]+)',sta)[-1])
  area=sum(areas[c] for c,_ in cells.values())
  # exact cell area from DEF? use rounded report only, label accordingly
  sm=[top,mode,len(ff1),len(f2data),len(f2ctl),len(outff),len(cells),area,wns,hold,val('pre_mux2','pre_ctrl'),val('post_decode'),val('post_data_restore'),val('post_bit_select'),val('out_inv'),comb_reported,sum(v[-1] for g,v in sums.items() if g.startswith('ff') or g=='valid_ff'),val('clock','icg'),sum(v[-1] for v in sums.values())]
  summ.append(sm);print(top,mode,'pre',sm[10],'post decoder',sm[11],'post restore',sm[12],'post bit',sm[13],'comb',sm[15],'seq',sm[16],'clock',sm[17],'total',sm[18])
for fn,header,rs in [
 ('instances.csv',['version','mode','group','instance','cell','internal_uW','switching_uW','leakage_uW','total_uW','pins'],rows),
 ('groups.csv',['version','mode','group','count','internal_uW','switching_uW','leakage_uW','total_uW'],groups),
 ('summary.csv',['version','mode','ff1','ff2_data','ff2_ctrl','ff_out','cells','area_um2','wns_ps','hold_ps','pre_mux_ctrl_uW','post_decoder_uW','post_data_restore_uW','post_bit_select_uW','out_inv_uW','comb_uW','seq_uW','clock_uW','total_uW'],summ)]:
 with open(P/fn,'w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rs)
