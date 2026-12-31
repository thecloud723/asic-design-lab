import csv,re,collections,json
from pathlib import Path
P=Path('mux-audit')
rows=[]; groups=[]
for top,folder in [('mux4_original',P),('isolated_mux4',P/'isolated'),('isolated_ao222',P/'isolated')]:
 net=Path('pnr',top,'routed.v').read_text()
 cells={m[2].replace(chr(92),''):(m[1].replace('_ASAP7_75t_R',''),dict(re.findall(r'\.(\w+)\(([^()]*)\)',m[3]))) for m in re.finditer(r'(?ms)^\s*(\w+)\s+(\S+)\s*\((\s*\.\w+\(.*?\)\s*)\);',net)}
 for mode in ('zero','sdf'):
  log=(folder/mode/('cell_power.log' if top=='mux4_original' else top+'-power.log')).read_text()
  data={m[4].replace(chr(92),''):[float(x)*1e6 for x in m[:4]] for m in re.findall(r'(?m)^ +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +(\S+) *$',log) if m[4].replace(chr(92),'') in cells}
  assert data.keys()==cells.keys()
  sums=collections.defaultdict(lambda:[0]*5)
  for n,(typ,pins) in cells.items():
   if n.startswith('clk'):g='clock'
   elif typ.startswith('DFF'):g='FF'
   elif re.fullmatch(r'y\[\d+\]',pins.get('Y','')):g='out_inv'
   elif top=='mux4_original' and n in [f'_{i:03d}_' for i in (97,98,107,108,110,112)]:g='shared_x_decode'
   elif top=='isolated_mux4' and n in [f'_{i:03d}_' for i in (51,52,53)]:g='shared_x_decode'
   elif top=='isolated_ao222':assert typ.startswith('AO222');g='bit_select'
   else:g='bit_select'
   rows.append([top,mode,g,n,typ,*data[n],json.dumps(pins,sort_keys=True)])
   sums[g][0]+=1
   for i,v in enumerate(data[n]):sums[g][i+1]+=v
  sumcomb=sum(v[-1] for k,v in sums.items() if k not in ('FF','clock'))
  comb=float(re.search(r'(?m)^Combinational\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)',log)[4])*1e6
  assert abs(sumcomb-comb)<.0001,(top,mode,sumcomb,comb)
  print(top,mode,dict(sums))
  for g,v in sums.items():groups.append([top,mode,g,*v])
for fname,header,records in [('instances.csv',['version','mode','group','instance','cell','internal_uW','switching_uW','leakage_uW','total_uW','pins'],rows),('groups.csv',['version','mode','group','count','internal_uW','switching_uW','leakage_uW','total_uW'],groups)]:
 with open(P/fname,'w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(records)
