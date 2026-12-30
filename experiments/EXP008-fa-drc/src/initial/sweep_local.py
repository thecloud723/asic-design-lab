import gen_local as g,placement as p,itertools,json,random,sys
from pathlib import Path
def pairs(ids):
 ps=p.variants(['P'+str(i) for i in ids],8)
 ns=p.variants(['N'+str(i) for i in ids],8)
 return [((pb+nb,-len(set(pa)&set(na))),pa,na)for pa,pb in ps for na,nb in ns if all(pa[k][1]==na[k][1] for k in set(pa)&set(na))]
pr=list(itertools.product(pairs(range(1,5)),pairs(range(5,9))))
random.Random(555).shuffle(pr)
# first baseline exact placement, then alternate
pr=[json.load(open('v10s2452o0f0p40r0m2e14.5/placement.json'))['rows']]+pr
w=int(sys.argv[1]);thread=int(sys.argv[2]);nthreads=int(sys.argv[3]);N=int(sys.argv[4])
for idx in range(thread,len(pr),nthreads):
 a,b=pr[idx];g.data['rows']=[a,b]
 for k in range(N):
  r=g.work(w,50000+w*10000+idx*N+k,1,0,0,False,80,14.5)
  if r:
   (r/'placement.json').write_text(json.dumps(g.data,indent=2));print(idx,w,r.name,flush=True)
