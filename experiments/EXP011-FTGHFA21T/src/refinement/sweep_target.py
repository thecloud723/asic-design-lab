import json,sys,glob
import route_target as g
p=json.load(open('placements.json'))[21];g.data=p
g.REFERENCE=json.load(open(glob.glob('*_dump/route.json')[0]))
shard,n=map(int,sys.argv[1:]);count=0
targets=[['B'],['HB'],['CI'],['CIB'],['H'],['B','CI','H'],['HB','CIB','H'],['HB','CI'],['B','CIB']]
for i in range(shard,len(targets),n):
 g.TARGET=targets[i]
 for k in range(10):
  seed=700000+i*1000+k
  r=g.work(13,seed,1,3 if k>=5 else 0,0,False,80 if k%2 else 40,14.5)
  if r:
   count+=1;(r/'placement.json').write_text(json.dumps(p,indent=2));(r/'source_index.txt').write_text(str(21))
   print(r.name,'target',targets[i],count,flush=True)
