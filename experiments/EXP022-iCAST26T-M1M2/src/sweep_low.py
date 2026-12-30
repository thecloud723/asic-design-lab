import gen_low324 as g,itertools,random,subprocess,pathlib,xml.etree.ElementTree as E,collections,csv,json
V=pathlib.Path(__import__('os').environ['VALIDATOR_DIR']);K=V/'klayout314'
P=pathlib.Path(__file__).parent
opts=[]
for n in (2,3,4):
 for k in itertools.combinations((1,5,12,14),n):opts.append(tuple((i,2) for i in k))
opts.append(tuple((i,2) for i in (1,5,8,10,12,14)))
best=999
n=0
with open('sweep_low.csv','w',buffering=1) as log:
 w=csv.writer(log);w.writerow(['sites','breaks','seed','status','drc','counts','path'])
 for b in opts:
  sites=18+sum(j for _,j in b)
  start=31000+n*1000;n+=1
  for seed in range(start,start+160):
   d=g.work(sites,seed,1,3,0,False,100,14.5,b)
   if not d: w.writerow([sites,b,seed,'no_route','','','']);continue
   with open(d/'drc.log','w') as f:
    p=subprocess.run([str(K),'-b','-r',str(V/'pdk/drc/asap7.lydrc'),'-rd',f'input={d}/yang26.gds','-rd','topcell=YANG26_PHYS32','-rd',f'report={d}/drc.lyrdb','-rd','threads=1'],stdout=f,stderr=subprocess.STDOUT)
   if p.returncode:print('DRC failed',d,flush=True);continue
   c=collections.Counter(i.findtext('category') for i in E.parse(d/'drc.lyrdb').findall('.//items/item'));s=sum(c.values())
   w.writerow([sites,b,seed,'routed',s,dict(c),d.name])
   if s<best:
    best=s;print('BEST',d,s,c,flush=True)
    (P/'bestlow.json').write_text(json.dumps({'path':str(d),'drc':s,'counts':c},indent=2))
   if s==2:
    print('DRC interior zero',d,flush=True);break
