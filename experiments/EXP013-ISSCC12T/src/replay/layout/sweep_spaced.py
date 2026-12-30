import json,sys,importlib
from pathlib import Path
p=Path(__file__).parent
h=sys.argv[1]
mod=importlib.import_module({'216':'gen_fa','270':'gen_fa270','324':'gen_fa324'}[h])
ds=json.load(open(p/'placements_spaced.json'))
done=[]
for j,d in enumerate(ds[:18]):
 mod.data=d
 for w in (d['cols'],d['cols']+1,d['cols']+2):
  for s in range(2):
   seed=30000+j*100+s*10
   o=mod.work(w,seed,N=6,strict=1,penalty=50)
   if o:
    done.append(str(o));print('SUCCESS',h,j,w,o.name,flush=True)
 (p/f'sweep-spaced-{h}.json').write_text(json.dumps(done))
