import gen_yang270 as g,sys,random
from pathlib import Path
w=int(sys.argv[1]); shard=int(sys.argv[2]); n=int(sys.argv[3])
for i in range(shard,60,n):
 r=g.work(w,1000+w*1000+i,1,0,0,False,35,14.5)
 if r:print(r.name,flush=True)
