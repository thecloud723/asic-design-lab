import json,sys
from pathlib import Path
import gen_fa432 as m
p=Path(__file__).resolve().parent
d=json.load(open(p/'placements_double.json'))
done=[]
# Explore equivalent placement patterns with different routing seeds.
for i,k in enumerate(range(0,len(d),max(1,len(d)//40))):
 s=d[k];m.data=s
 for w in [s['cols'],s['cols']+1]:
  for seed in [20000+i*20,20003+i*20]:
   o=m.work(w,seed,N=4,strict=1,penalty=60)
   if o:done.append(str(o)); print('SUCCESS',i,k,w,o.name,flush=True)
 (p/'sweep432.json').write_text(json.dumps(done))
