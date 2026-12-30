import gen_shift as g,itertools,json,collections,copy,math
from pathlib import Path
d=json.load(open('route_dump.json'))
base=({n:set(map(tuple,p)) for n,p in d['paths'].items()},{n:set(tuple(sorted((tuple(a),tuple(b)))) for a,b in es) for n,es in d['edges'].items()})
def segs(p):
 by=collections.defaultdict(list)
 for z,x,y in p:
  if z==1:by[x].append(y)
 out=[]
 for x,ys in by.items():
  ys=sorted(ys);acc=[ys[0]]
  for y in ys[1:]:
   if y==acc[-1]+2:acc.append(y)
   else:out.append((x,tuple(acc)));acc=[y]
  out.append((x,tuple(acc)))
 return out
def moves(R):
 for n,p in R[0].items():
  for x,ys in segs(p):
   for dx in [-2,-1,1,2]:
    if 1<=x+dx<=16:yield n,x,ys,dx
def move(R,m):
 ps,es=copy.deepcopy(R);n,x,ys,dx=m;newx=x+dx
 affected={(1,x,y) for y in ys}
 newp={(1,newx,y) for y in ys}
 if not affected.issubset(ps[n]):return None
 ps[n]-=affected;ps[n]|=newp
 ne=set()
 for a,b in es[n]:
  aa=(a[0],newx,a[2]) if a in affected else a;bb=(b[0],newx,b[2]) if b in affected else b
  if aa==a and bb==b:ne.add((a,b));continue
  if aa[0]==bb[0]:
   ne.add(tuple(sorted((aa,bb))));continue
  # new via transfers on moved x and extends adjacent layer metal
  m3=aa if aa[0]==1 else bb;oldside=bb if aa[0]==1 else aa
  if oldside[0] not in (0,2):return None
  z,ox,y=oldside;side=(z,newx,y);ps[n].add(side)
  ne.add(tuple(sorted((m3,side))))
  lo,hi=sorted((ox,newx))
  for q in range(lo,hi+1):ps[n].add((z,q,y))
  for q in range(lo,hi):ne.add(((z,q,y),(z,q+1,y)))
 es[n]=ne
 # reject same-layer node collision across different nets 
 occ={}
 for net,p in ps.items():
  for q in p:
   if q in occ and occ[q]!=net:return None
   occ[q]=net
 return ps,es
def proxy(R):
 ps,es=R;vscore=0
 for z in [0,1]:
  v={(a[1]*27,a[2]*18) for ee in es.values() for a,b in ee if a[0]!=b[0] and a[0]==z}
  w,h=g.via_wh[z]
  for a,b in itertools.combinations(v,2):
   dx=abs(a[0]-b[0])-w;dy=abs(a[1]-b[1])-h
   if dx<=0 or dy<=0:bad=max(dx,dy)<18
   else:bad=math.hypot(dx,dy)<23
   vscore+=bad
 m=[]
 for n,p in ps.items():
  for x,ys in segs(p):m.append((n,x*27-9,x*27+9,min(ys)*18-17,max(ys)*18+17))
 mscore=0
 for a,b in itertools.combinations(m,2):
  dx=max(a[1]-b[2],b[1]-a[2]);dy=max(a[3]-b[4],b[3]-a[4])
  if dx<=0 and dy<=0:
   if a[0]!=b[0]:mscore+=10
   continue
  gap=math.hypot(max(0,dx),max(0,dy))
  if gap<20:mscore+=1
 return vscore,mscore,sum(len(p) for p in ps.values())
print('base',proxy(base))
def sig(R):return tuple(sorted((n,tuple(sorted(p))) for n,p in R[0].items()))
seen={sig(base)};beam=[(proxy(base),[],base)];rank=[]
for depth in range(1,5):
 cand=[]
 for score,h,R in beam:
  for m in moves(R):
   r=move(R,m)
   if not r:continue
   sign=sig(r)
   if sign in seen:continue
   seen.add(sign)
   k=proxy(r);cand.append((k,h+[m],r))
 cand.sort(key=lambda a:a[0][0]*4+a[0][1]*2+a[0][2]*.01)
 beam=cand[:30];rank+=beam
 print('depth',depth,'count',len(cand),'best',beam[0][0] if beam else None,flush=True)
 if not beam:break
rank.sort(key=lambda a:a[0][0]*4+a[0][1]*2+a[0][2]*.01)
for i,(score,h,r) in enumerate(rank[:70]):
 g.ROUTE=r;out=g.work(10,810000+i,1,0,0,False,40,14.5)
 (out/'changes.json').write_text(json.dumps({'score':score,'moves':h}))
 print(out.name,score,h,flush=True)
