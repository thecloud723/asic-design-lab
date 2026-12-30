import itertools,json,random,sys
from pathlib import Path
import gen_fa16_m2cap as g,placement as p
def pairs(ids,cols):
 ps=p.variants(['P'+str(i) for i in ids],cols)
 ns=p.variants(['N'+str(i) for i in ids],cols)
 return [((pb+nb,-len(set(pa)&set(na))),pa,na) for pa,pb in ps for na,nb in ns if all(pa[k][1]==na[k][1] for k in set(pa)&set(na))]
def run(w,k=0,parts=2,N=160):
 pr=list(itertools.product(pairs(range(1,5),8),pairs(range(5,9),8)))
 print(len(pr),'placement combos',flush=True)
 random.Random(20261229+w).shuffle(pr)
 for i,(a,b) in enumerate(pr[:N]):
  if i%parts!=k:continue
  g.data['rows']=[a,b]
  r=g.work(w,30000+10000*w+i*3,3,0,0,False,40,14.5)
  if r:
   (r/'placement.json').write_text(json.dumps(g.data,indent=2)); print(i,w,r.name,flush=True)
if __name__=='__main__':run(*map(int,sys.argv[1:]))
