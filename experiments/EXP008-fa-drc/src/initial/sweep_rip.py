import gen_ripup as g,itertools,sys,random,json
from pathlib import Path
thread=int(sys.argv[1]);N=int(sys.argv[2])
rng=random.Random(870+thread)
for i in range(N):
 if i%5==0:g.RIP={'A','B','H'}
 else:g.RIP={'A','B','H'}|set(rng.sample(['HB','BB','CO','S','CI'],rng.randint(1,5)))
 g.HARD=(i%4==0);g.M3P=[5,20,60][i%3]
 r=g.work(10,600000+thread*10000+i,1,0,0,False,[40,80,160][i%3],14.5)
 if r:
  m=json.load(open(r/'metrics.json'));print(r.name,m['via_conf'],m['m3_conf'],m['routing_nodes'],g.RIP,flush=True)
