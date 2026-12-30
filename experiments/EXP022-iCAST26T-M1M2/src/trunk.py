import json,itertools,sys,collections,math
p=json.load(open('placement.json'))['rows'][0];ports=collections.defaultdict(set)
for kind,arr in zip('PN',p[1:]):
 for col,t in arr.items():
  col=int(col);ports[t[1]].add((2*col+1,144))
  for x,n in [(2*col,t[2]),(2*col+2,t[3])]:
   if n not in ('VSS','VDD'):ports[n].add((x,252 if kind=='P' else 36))
# M1 rectangles, M2 rectangle and V1s. Distances nm, use 18 nm minimum along long edges, 25 corner near short. 
def shapes(n,y):
 pts=ports[n];xs=[p[0]*27 for p in pts];xmin,xmax=min(xs),max(xs)
 m1=[(x*27-9,min(py-18,y-14.5),x*27+9,max(py+18,y+14.5)) for x,py in pts]
 m2=[(xmin-14.5,y-9,xmax+14.5,y+9)]
 vias=[(x-9,y-9,x+9,y+9) for x in set(xs)]
 return (m1,m2,vias)
def gap(a,b):
 return max(0,max(a[0],b[0])-min(a[2],b[2])),max(0,max(a[1],b[1])-min(a[3],b[3]))
def score(s1,s2):
 ans=0
 for layer,(a,b) in enumerate(zip(s1,s2)):
  for p in a:
   for q in b:
    x,y=gap(p,q)
    if layer==2:
     viol=math.hypot(x,y)<(18 if x==0 or y==0 else 23)
    else:
     viol=(x==0 and y<18) or (y==0 and x<18) or math.hypot(x,y)<20
    ans+=viol
 return ans
n=list(ports);T=list(range(36,289,36));C={(a,ya,b,yb):score(shapes(a,ya),shapes(b,yb)) for a,b in itertools.permutations(n,2) for ya in T for yb in T}
print(dict(ports))
import random
best=999
for seed in range(100):
 rng=random.Random(seed)
 v={a:rng.choice(T) for a in n}
 for it in range(200):
  for a in rng.sample(n,len(n)):
   s={y:sum(C[a,y,b,v[b]] for b in n if a!=b) for y in T}
   m=min(s.values());v[a]=rng.choice([y for y in T if s[y]==m])
  z=sum(C[a,v[a],b,v[b]] for a,b in itertools.combinations(n,2))
  if z<best:
   best=z;print('best',z,v,flush=True);open('besttrunk.json','w').write(json.dumps({'score':z,'assigned':v}))
  if z==0:sys.exit(0)
  if it%5==0:v[rng.choice(n)]=rng.choice(T)
