import json,random,gen_low324 as g,itertools,copy,collections,subprocess,pathlib,xml.etree.ElementTree as E,csv
P=pathlib.Path(__file__).parent;V=pathlib.Path(__import__('os').environ['VALIDATOR_DIR']);K=V/'klayout314'
origin=json.load(open('placement.json'));base=origin['rows'][0];p,n=base[1:]
edges={int(k):(v,n[k]) for k,v in p.items()};adj=collections.defaultdict(list)
for k,(v,_) in edges.items():
 adj[v[2]].append(k);adj[v[3]].append(k) if v[2]!=v[3] else None
# ensure P/N terminal correspondence even after reordering
mapping={}
for a,b in edges.values():
 for x,y in zip(a[2:],b[2:]):assert mapping.setdefault(x,y)==y
def order(seed):
 rng=random.Random(seed);unused=set(edges);stack=[('VDD',None)];out=[]
 while stack:
  v,_=stack[-1];cand=[k for k in adj[v] if k in unused]
  if cand:
   k=rng.choice(cand);unused.remove(k);t=edges[k][0];w=t[3] if t[2]==v else t[2];stack.append((w,k))
  else:out.append(stack.pop())
 out=out[::-1];assert len(out)==17
 pp={};nn={};supply=[]
 for i,((u,_),(v,k)) in enumerate(zip(out,out[1:]),1):
  a,b=edges[k];pp[str(i)]=[a[0],a[1],u,v];nn[str(i)]=[b[0],b[1],mapping[u],mapping[v]]
  if v=='VDD' and i!=16:supply.append(i)
 return {'cols':18,'rows':[[[0,-16],pp,nn]]},supply
best=99
with open('euler.csv','w',buffering=1) as log:
 w=csv.writer(log);w.writerow(['order_seed','route_seed','sites','breaks','status','drc','counts','path'])
 for s in range(100):
  d,sup=order(s)
  # test supply cuts; extra blank columns also distributed at high degree nets when supply sparse
  bs=tuple((x,2)for x in sup)
  if len(bs)<3:bs=tuple(sorted(set(bs+tuple((i,2)for i in (4,8,12)))))
  sites=18+sum(y for x,y in bs)
  g.data=d
  for rs in range(60000+s*20,60000+s*20+20):
   res=g.work(sites,rs,1,2,0,False,100,14.5,bs)
   if res is None:w.writerow([s,rs,sites,bs,'no_route','','','']);continue
   (res/'placement.json').write_text(json.dumps(d,indent=2))
   with open(res/'drc.log','w') as f:
    cp=subprocess.run([str(K),'-b','-r',str(V/'pdk/drc/asap7.lydrc'),'-rd',f'input={res}/yang26.gds','-rd','topcell=YANG26_PHYS32','-rd',f'report={res}/drc.lyrdb','-rd','threads=1'],stdout=f,stderr=subprocess.STDOUT)
   if cp.returncode:print('DRC fail',res,flush=True);continue
   c=collections.Counter(i.findtext('category') for i in E.parse(res/'drc.lyrdb').findall('.//items/item'));z=sum(c.values())
   w.writerow([s,rs,sites,bs,'routed',z,dict(c),res.name])
   if z<best:
    best=z;print('BEST',res,z,c,flush=True)
    (P/'besteuler.json').write_text(json.dumps({'path':str(res),'drc':z,'counts':c},indent=2))
   if z==2:raise SystemExit
