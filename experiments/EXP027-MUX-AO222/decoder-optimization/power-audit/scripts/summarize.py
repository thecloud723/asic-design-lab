import re,json,csv,pathlib,collections
P=pathlib.Path('power-audit')
rows=[]; sums=[]; types=[]
for d in sorted(P.glob('*-*')):
 if not d.is_dir():continue
 top,mode=d.name.rsplit('-',1)
 net=pathlib.Path('pnr',top,'routed.v').read_text()
 cells={m[2].lstrip('\\'):(m[1],dict(re.findall(r'\.(\w+)\(([^()]*)\)',m[3]))) for m in re.finditer(r'(?ms)^\s*(\w+)\s+(\S+)\s*\((\s*\.\w+\(.*?\)\s*)\);',net)}
 dec={n for n in cells if re.fullmatch(r'_19[0-5]_',n) or n.startswith('dec_')}
 ao={n for n,(c,p) in cells.items() if c.startswith('AO222')}
 ff={n for n,(c,p) in cells.items() if c.startswith('DFF')}
 clk={n for n in cells if n.startswith('clk')}
 comb=set(cells)-ff-clk
 # Find coefficient data upstream logic, stopping at registers and CTS
 drivers={p['Y']:n for n,(c,p) in cells.items() if 'Y' in p}
 def trace(seeds):
  seen=set()
  def one(w):
   n=drivers.get(w)
   if n is None or n not in comb or n in seen:return
   seen.add(n)
   for p,w2 in cells[n][1].items():
    if p!='Y':one(w2)
  for s in seeds:one(s)
  return seen
 coeff=trace([f'd{i}[{b}]' for i in range(3) for b in range(8)])
 assert not coeff & (ao|dec),coeff&(ao|dec)
 remain=comb-dec-ao-coeff
 print(d.name,'counts',len(cells),len(comb),len(dec),len(ao),len(coeff),len(remain), 'remaining', [(n,cells[n]) for n in sorted(remain)])
 groups={n:g for g,ns in [('decoder',dec),('AO222',ao),('coefficient',coeff),('other_comb',remain),('FF',ff),('clock',clk)] for n in ns}
 log=(d/'cell_power.log').read_text()
 data=[dict(zip(('internal','switching','leakage','total','name'),[*map(float,m[:4]),m[4].replace(chr(92),"")])) for m in re.findall(r'(?m)^ +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +([0-9.e+-]+) +(\S+) *$',log) if m[4].replace(chr(92),"") in cells]
 assert set(x['name'] for x in data)==set(cells),(set(cells)-set(x['name'] for x in data),set(x['name'] for x in data)-set(cells))
 sums1=collections.defaultdict(lambda:[0]*5);type1=collections.defaultdict(lambda:[0]*5)
 for q in data:
  n=q['name'];g=groups[n];typ=cells[n][0].replace('_ASAP7_75t_R','')
  vals=[q[k]*1e6 for k in ('internal','switching','leakage','total')]
  rows.append([top,mode,g,n,typ,*vals,json.dumps(cells[n][1],sort_keys=True)])
  for obj in [sums1[g],type1[g,typ]]:
   obj[0]+=1
   for i,v in enumerate(vals):obj[i+1]+=v
 print('GROUPS',d.name,dict(sums1))
 direct=sum(sums1[g][-1] for g in ('decoder','AO222','coefficient','other_comb'))
 reported=float(re.search(r'(?m)^Combinational\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)',log)[4])*1e6
 assert abs(direct-reported)<.0001,(direct,reported)
 for g,vals in sorted(sums1.items()):sums.append([top,mode,g,*vals])
 for (g,typ),vals in sorted(type1.items()):types.append([top,mode,g,typ,*vals])
for fn,header,rs in [('instances.csv',['version','mode','group','instance','cell','internal_uW','switching_uW','leakage_uW','total_uW','pins'],rows),('groups.csv',['version','mode','group','count','internal_uW','switching_uW','leakage_uW','total_uW'],sums),('cell_types.csv',['version','mode','group','cell','count','internal_uW','switching_uW','leakage_uW','total_uW'],types)]:
 with open(P/fn,'w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rs)
