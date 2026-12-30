import itertools, collections, random, json, pathlib, heapq, functools
ROOT=pathlib.Path(__file__).resolve().parent
T={}
for l in (ROOT/'FTGHFA21_00.cdl').read_text().splitlines():
 if l.startswith(('MP','MN')):
  nam,d,g,s,b,*_=l.split()
  T[nam[1:]]=(g,d,s)
rng=random.Random(7331)
by=collections.defaultdict(lambda:[[],[]])
for name,(g,*_) in T.items():by[g][name.startswith('N')].append(name)
def pairing():
 out=[]
 for g,(ps0,ns0) in by.items():
  ps=ps0[:];ns=ns0[:];rng.shuffle(ps);rng.shuffle(ns)
  out.extend((p,n) for p,n in itertools.zip_longest(ps,ns))
 rng.shuffle(out)
 return out
def solve(cols):
 # Exact subset DP for fixed row pairing and orientations. D/S interchangeable.
 opts=[]
 for p,n in cols:
  ot=[]
  for po,no in itertools.product((0,1),repeat=2):
   if p is None and po or n is None and no:continue
   def orient(t,o):
    if t is None:return None
    g,a,b=T[t]
    return (t,g,b,a) if o else (t,g,a,b)
   ot.append((orient(p,po),orient(n,no)))
  opts.append(ot)
 m=len(opts);DP={}
 for i,ot in enumerate(opts):
  for j,state in enumerate(ot):DP[(1<<i,i,j)]=(0,((i,j),))
 def can_join(a,b):return all(x is None or y is None or x[3]==y[2] for x,y in zip(a,b))
 for mask in range(1,1<<m):
  for i,ot in enumerate(opts):
   for j,state in enumerate(ot):
    key=(mask,i,j)
    if key not in DP:continue
    cost,path=DP[key]
    for k in range(m):
     if mask>>k&1:continue
     # keep unmatched P-only column at one end (avoids 2-pitch N diffusion gap)
     if None in state and len(path)>1:continue
     for q,target in enumerate(opts[k]):
      if None in target and len(path)+1!=m:continue
      new=(mask|(1<<k),k,q)
      cc=cost+(1 if can_join(state,target) else 3)
      if new not in DP or cc<DP[new][0]:
       DP[new]=(cc,path+((k,q),))
 final=min((v for k,v in DP.items() if k[0]==(1<<m)-1),default=None)
 if not final:return None
 cost,path=final
 p={};n={};pos=1;last=None
 for i,j in path:
  state=opts[i][j]
  if last is not None:pos+=1 if can_join(last,state) else 3
  if state[0]:p[pos]=state[0]
  if state[1]:n[pos]=state[1]
  last=state
 return [cost,p,n],pos
def hpwl(rows):
 pts=collections.defaultdict(list)
 for i,(score,p,n) in enumerate(rows):
  for y,ds in enumerate([p,n]):
   for x,(id,g,a,b) in ds.items():
    pts[g].append((2*x+1,3*i+1))
    pts[a].append((2*x,3*i+y*2))
    pts[b].append((2*x+2,3*i+y*2))
 return sum((max(a for a,b in vs)-min(a for a,b in vs))+(max(b for a,b in vs)-min(b for a,b in vs)) for k,vs in pts.items() if k not in ('VDD','VSS'))
sols={}
for it in range(700):
 cols=pairing();a,b=cols[:6],cols[6:]
 # P-only unmatched to row with 6 columns
 if all(x[1] for x in a):
  j=next(j for j,x in enumerate(b) if x[1] is None);a[0],b[j]=b[j],a[0]
 aa,bb=solve(a),solve(b)
 if aa is None or bb is None:continue
 rows=[aa[0],bb[0]]
 # ensure last active/gate has margin for VSS rail stitch at right.
 w=max(aa[1],bb[1])+3
 if w>18:continue
 score=(w,hpwl(rows),aa[0][0]+bb[0][0])
 sig=repr(rows)
 sols[sig]=(score,rows)
 if it%100==0:print(it,len(sols),min(v[0] for v in sols.values()),flush=True)
best=sorted(sols.values(),key=lambda z:z[0])[:90]
for i,(score,rows) in enumerate(best):print(i,score)
(ROOT/'placements.json').write_text(json.dumps([dict(score=s,rows=r,cols=s[0]) for s,r in best],indent=2))
