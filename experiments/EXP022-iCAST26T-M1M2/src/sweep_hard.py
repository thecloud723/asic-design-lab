import gen_low324 as g,itertools,subprocess,pathlib,xml.etree.ElementTree as E,collections,csv,json
V=pathlib.Path(__import__('os').environ['VALIDATOR_DIR']);K=V/'klayout314';P=pathlib.Path(__file__).parent
best=99
opt=[(28,[(1,2),(5,2),(12,2),(14,2)])] + [(18+sum(w for _,w in b)+ex,b) for b in [[(1,3),(5,3),(12,3),(14,3)],[(1,4),(5,4),(12,4),(14,4)],[(1,2),(5,2),(12,2),(14,2),(8,2),(10,2)],[(1,4),(5,4),(12,4),(14,4),(8,3),(10,3)]] for ex in (0,4,8)]
with open('hard.csv','w',buffering=1) as log:
 w=csv.writer(log);w.writerow(['sites','breaks','seed','status','drc','counts','path'])
 for k,(sites,b) in enumerate(opt):
  for rs in range(80000+k*200,80000+k*200+120):
   p=g.work(sites,rs,1,4,0,False,100,14.5,b)
   if p is None:w.writerow([sites,b,rs,'no_route','','','']);continue
   with open(p/'drc.log','w') as f:
    cp=subprocess.run([str(K),'-b','-r',str(V/'pdk/drc/asap7.lydrc'),'-rd',f'input={p}/yang26.gds','-rd','topcell=YANG26_PHYS32','-rd',f'report={p}/drc.lyrdb','-rd','threads=1'],stdout=f,stderr=subprocess.STDOUT)
   if cp.returncode:continue
   c=collections.Counter(i.findtext('category') for i in E.parse(p/'drc.lyrdb').findall('.//items/item'));z=sum(c.values())
   w.writerow([sites,b,rs,'routed',z,dict(c),p.name])
   if z<best:
    best=z;print('BEST',p,z,c,flush=True);(P/'besthard.json').write_text(json.dumps({'path':str(p),'drc':z,'counts':c},indent=2))
   if z==2:raise SystemExit
