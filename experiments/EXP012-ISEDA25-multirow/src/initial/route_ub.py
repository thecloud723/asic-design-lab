import gen_mrsoft as g
import sys, json, random, pathlib, time
R=pathlib.Path(__file__).parent
cs=json.load(open('candidates_ub8.json'))
# best 180 by proxy + balanced row assignment diversity
sel=list(range(100));random.Random(431).shuffle(sel)
others=list(range(180,len(cs)));random.Random(124).shuffle(others);sel+=others[:40]
w,shard,shards=map(int,sys.argv[1:4])
t=time.time()
for i in sel[shard::shards]:
 g.data=cs[i]
 for k in range(2):
  try:
   r=g.work(w,900000+w*100000+i*4+k,1,0,0,False,80,14.5)
  except AssertionError: continue
  if r:
   (r/'placement.json').write_text(json.dumps(cs[i],indent=2))
   print(i,w,r.name,round(time.time()-t,3),flush=True)
