import json,sys
import route_hard as g
all=json.load(open('placements.json'))
idx=int(sys.argv[1]);shard=int(sys.argv[2]);n=int(sys.argv[3]); count=0
p=all[idx];g.data=p
for k in range(shard,64,n):
 sites=max(13,p['cols'])+(1 if k%10==9 else 0)
 seed=500000+idx*1000+k*7
 r=g.work(sites,seed,2,3,0,False,40,14.5)
 if r:
  count+=1;(r/'placement.json').write_text(json.dumps(p,indent=2));(r/'source_index.txt').write_text(str(idx))
  print(r.name,'count',count,flush=True)
 if count>=15:break
