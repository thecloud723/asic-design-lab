import gen_low270 as g,subprocess,pathlib,xml.etree.ElementTree as E,collections,csv,json
P=pathlib.Path(__file__).parent;V=pathlib.Path(__import__('os').environ['VALIDATOR_DIR']);K=V/'klayout314'
opts=[(),((1,2),(5,2),(12,2),(14,2)),((1,2),(5,2),(8,2),(10,2),(12,2),(14,2)),((1,3),(5,3),(12,3),(14,3))]
with open('sweep270.csv','w',buffering=1) as log:
 w=csv.writer(log);w.writerow(['sites','breaks','seed','strict','status','drc','counts','path'])
 best=999
 for k,b in enumerate(opts):
  sites=18+sum(j for _,j in b)
  for strict in (0,2,3):
   for s in range(90000+k*500+strict*100,90000+k*500+strict*100+80):
    p=g.work(sites,s,1,strict,0,False,100,14.5,b)
    if not p:w.writerow([sites,b,s,strict,'no_route','','','']);continue
    with open(p/'drc.log','w') as f:
     cp=subprocess.run([str(K),'-b','-r',str(V/'pdk/drc/asap7.lydrc'),'-rd',f'input={p}/yang26.gds','-rd','topcell=YANG26_PHYS32','-rd',f'report={p}/drc.lyrdb','-rd','threads=1'],stdout=f,stderr=subprocess.STDOUT)
    if cp.returncode:continue
    c=collections.Counter(i.findtext('category') for i in E.parse(p/'drc.lyrdb').findall('.//items/item'));z=sum(c.values())
    w.writerow([sites,b,s,strict,'routed',z,dict(c),p.name])
    if z<best:best=z;print('BEST',p,z,c,flush=True);(P/'best270.json').write_text(json.dumps({'path':str(p),'drc':z,'counts':c},indent=2))
    if z==2:raise SystemExit
