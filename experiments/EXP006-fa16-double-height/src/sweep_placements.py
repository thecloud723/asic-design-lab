import gen_fa16 as g, placement as p, itertools, json,random
from pathlib import Path
def pairs(ids):
 ps=p.variants(['P'+str(i) for i in ids],8)
 ns=p.variants(['N'+str(i) for i in ids],8)
 return [((pb+nb,-len(set(pa)&set(na))),pa,na)for pa,pb in ps for na,nb in ns if all(pa[k][1]==na[k][1] for k in set(pa)&set(na))]
pr=list(itertools.product(pairs(range(1,5)),pairs(range(5,9))))
random.Random(777).shuffle(pr)
for i,(a,b) in enumerate(pr):
 g.data['rows']=[a,b]
 for w in (10,12):
  r=g.work(w,2000+4*i,4,0,0,False,40)
  if r:
   (r/'placement.json').write_text(json.dumps(g.data,indent=2))
   print(i,w,r.name,flush=True)
