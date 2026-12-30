import json,sys,random,time
import route as g
from pathlib import Path
all=json.load(open('placements.json'))
shard,n=map(int,sys.argv[1:3])
count=0
for i in range(shard,min(len(all),36),n):
 p=all[i];g.data=p
 # Try first compact then 1 additional site; same netlist. Many routed variants.
 for pad in (0,1,2):
  sites=p['cols']+pad
  for k,(strict,penalty) in enumerate(((0,40),(1,80),(0,80),(0,25))):
   seed=200000+i*1000+pad*100+k*7
   r=g.work(sites,seed,3,strict,0,False,penalty,14.5)
   if r:
    count+=1;(r/'placement.json').write_text(json.dumps(p,indent=2));(r/'source_index.txt').write_text(str(i))
    print(r.name,'placement',i,'count',count,flush=True)
   if count>=24:quit()
