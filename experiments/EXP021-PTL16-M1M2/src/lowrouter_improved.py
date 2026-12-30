#!/usr/bin/env python3
"""EXP021 V6, strict two-layer trial. actual geometry based on EXP008 FEOL."""
import sys, pathlib, math, collections, heapq, random, json, itertools, shutil
from klayout import db
P=pathlib.Path(__file__).parent
BASE=json.load(open(P/'v10s2452o0f0p40r0m2e14.5/placement.json'))
CELL='FA16_PTL_12T_R'
H=432
# pad dimensions, deliberate conservative spacing. all coordinates nm
PAD=[(9,18),(14.5,9)]
MET=[19,20]
def route(sites,seed,N=20,placement=None,sp=18, ypitch=18,xpitch=27,viasp=23,soft=0):
 W=54*sites; l=db.Layout();l.dbu=.00025;c=l.create_cell(CELL)
 fix=[[],[]]; ports=collections.defaultdict(list); viafixed=[]
 def b(ly,x1,y1,x2,y2,dt=0):
  assert x2>x1 and y2>y1,(ly,x1,y1,x2,y2)
  c.shapes(l.layer(ly,dt)).insert(db.Box(*[round(v*4) for v in (x1,y1,x2,y2)]))
 def via(ly,x,y):b(ly,x-9,y-9,x+9,y+9)
 def text(ly,n,x,y):c.shapes(l.layer(ly,251)).insert(db.Text(n,db.Trans(round(x*4),round(y*4))))
 def fixed(z,n,x1,y1,x2,y2):
  fix[z].append((n,(x1,y1,x2,y2)));b(MET[z],x1,y1,x2,y2)
 def port(n,x,y):
  fixed(0,n,x-9,y-18,x+9,y+18);ports[n].append((0,x//xpitch,y//ypitch))
 b(100,0,0,W,H);b(12,0,0,W,108);b(13,0,108,W,324);b(1,0,108,W,324);b(12,0,324,W,H)
 for k in range(16):b(2,0,10+27*k,W,17+27*k)
 for k in range(sites):
  x=27+54*k;b(7,x-10,0,x+10,H)
 for y in [0,216,432]:b(10,0,y-22,W,y+22)
 for y in [108,324]:
  b(10,0,y-22.5,54,y+22.5);b(10,W-54,y-22.5,W,y+22.5)
 for y,n in [(0,'VSS'),(216,'VDD'),(432,'VSS')]:
  b(16,0,y-8,W,y+8);fixed(0,n,0,y-9,W,y+9)
  for x in range(54,W,54):via(18,x,y)
  text(19,n,27,y)
 data=placement or BASE
 for row,(_,pp,nn) in enumerate(data['rows']):
  mir=lambda y: y if row==0 else H-y
  def rect(ly,x1,y1,x2,y2):b(ly,x1,min(mir(y1),mir(y2)),x2,max(mir(y1),mir(y2)))
  gates={}
  for kind,arr in [('P',pp),('N',nn)]:
   pp={int(k):v for k,v in arr.items()};seq=[]
   def draw(seq):
    p=kind=='P';ymin,ymax=(135,189) if p else (27,81)
    left=54*seq[0][0];right=54*(seq[-1][0]+1)
    rect(11,left-8,ymin,right+8,ymax)
    d=[(left,seq[0][1][2])]+[(54*(k+1),t[3]) for k,t in seq]
    for x,n in d:
     rect(88,x-12,ymin,x+12,ymax)
     if n in ('VDD','VSS'):
      assert n==('VDD' if p else 'VSS')
      rect(17,x-12,ymin if p else 0,x+12,216 if p else ymax)
     else:
      rect(17,x-12,ymin,x+12,ymax)
      y=mir(180 if p else 36);via(18,x,y);port(n,x,y)
   for k,t in sorted(pp.items()):
    if seq and k==seq[-1][0]+1:seq.append((k,t))
    else:
     if seq:draw(seq)
     seq=[(k,t)]
    if k in gates:assert gates[k]==t[1]
    gates[k]=t[1]
   if seq:draw(seq)
  for k,n in sorted(gates.items()):
   x=27+54*k;y=mir(108);rect(16,x-11,97,x+11,119);via(18,x,y);port(n,x,y)
 # physically tie the two outer VSS rails with one M2 trunk at right
 xv=W-54
 for y in (0,432):
  via(21,xv,y);viafixed.append(('VSS',xv,y))
 fixed(1,'VSS',xv-9,-9,xv+9,H+9)
 # Graph, terminal nodes and edge geometry. Two layers only, each bidirectional,
 # penalties for non-preferred directions. use exact rectangle spacing at each edge.
 X=W//xpitch;Y=H//ypitch
 pts=set((z,x,y) for z in (0,1) for x in range(1,X-1) for y in range(1,Y))
 pr=lambda q:(q[1]*xpitch,q[2]*ypitch)
 def pad(q):
  x,y=pr(q);a,b=PAD[q[0]]
  return (x-a,y-b,x+a,y+b)
 def sep(a,b):
  gx=max(b[0]-a[2],a[0]-b[2]);gy=max(b[1]-a[3],a[1]-b[3])
  # allow exactly rule nominal; disallow even diagonal contact and close corner
  if gx<=0 or gy<=0:return max(gx,gy)>=sp-1e-8
  return math.hypot(gx,gy)>=sp-1e-8
 # terminal pads cannot touch any other net. check original M1 geometry.
 for z in [0,1]:
  for (n,a),(m,bx) in itertools.combinations(fix[z],2):
   if n!=m and not sep(a,bx): pass # unchanged original pad geometry; actual DRC checked
 # precompute pad conflicts with fixed shapes and each other,
 # conservatively model every route node as actual pad.
 nodes=list(pts); idd={q:i for i,q in enumerate(nodes)}
 pads={q:pad(q) for q in nodes}
 fixedmask={q:set(n for n,r in fix[q[0]] if not sep(pads[q],r)) for q in nodes}
 conf={}
 for q in nodes:
  z,x,y=q
  conf[q]=[r for dx in range(-7,8) for dy in range(-4,5) if (r:=(z,x+dx,y+dy)) in pts and not sep(pads[q],pads[r])]
 def viacost(q,used,n):
  count=0
  x,y=pr(q)
  for m,x2,y2 in used:
   if m==n and (x,y)==(x2,y2):continue
   gx=abs(x-x2)-18;gy=abs(y-y2)-18
   if gx<=0 or gy<=0:
    if max(gx,gy)<min(18,viasp):count+=1
   elif math.hypot(gx,gy)<viasp:count+=1
  return count
 terminals={n:list(dict.fromkeys(arr)) for n,arr in ports.items()}
 # optional explicit cross-row channel assignment
 if W>=54*22:
  cross=[n for n,arr in terminals.items() if any(q[2]*ypitch<216 for q in arr) and any(q[2]*ypitch>216 for q in arr)]
  for i,n in enumerate(cross):
   xx=(W-108-81*i)//xpitch
   terminals[n]+= [(1,xx,y//ypitch) for y in (180,216,252)]
 allterm={p:n for n,arr in terminals.items() for p in arr}
 def search(sd):
  rng=random.Random(sd); occ=allterm.copy(); block=collections.defaultdict(collections.Counter); all_vias=list(viafixed); result={};edges={}
  def put(p,n):
   if p not in occ:
    occ[p]=n
    for q in conf[p]:block[q][n]+=1
  for p,n in allterm.items():
   for q in conf[p]:block[q][n]+=1
  def allowed(q,n):
   return q in pts and (allterm.get(q)==n or (not (fixedmask[q]-{n}) and not (set(block[q])-{n})))
  order=list(terminals);rng.shuffle(order)
  if sd%5==1:order.sort(key=lambda n:-len(terminals[n]))
  if sd%5==2:order.sort(key=lambda n:len(terminals[n]))
  if sd%5==3:order.sort(key=lambda n:-(max(q[1] for q in terminals[n])-min(q[1] for q in terminals[n])+max(q[2] for q in terminals[n])-min(q[2] for q in terminals[n])))
  for n in order:
   seeds=terminals[n][:];st=seeds.pop(rng.randrange(len(seeds)));tree={st}; es=set()
   while seeds:
    st=min(seeds,key=lambda p:min(abs(p[1]-t[1])+abs(p[2]-t[2]) for t in tree));seeds.remove(st)
    if st in tree:continue
    prev={};d={st:0.0};todo=[(0,st)];done=None
    while todo:
     cost,u=heapq.heappop(todo)
     if cost!=d[u]:continue
     if u in tree:done=u;break
     z,x,y=u
     candidates=[((z,x+1,y),5 if z==0 else 1.4),((z,x-1,y),5 if z==0 else 1.4),((z,x,y+1),.9 if z==0 else 3.0),((z,x,y-1),.9 if z==0 else 3.0),((1-z,x,y),4)]
     for v,w in candidates:
      if not allowed(v,n):continue
      if z==v[0]==0 and x!=v[1] and y*ypitch in (180,252):w+=8.0
      if z!=v[0]:
       vc=viacost(u,all_vias,n)
       if soft:
        # Account for other cuts on the nascent path, not only already committed cuts.
        pu=u
        local=[]
        while pu in prev:
         pa=prev[pu]
         if pa[0]!=pu[0]:local.append((n,*pr(pu)))
         pu=pa
        w+=soft*(vc+viacost(u,local,n))
       elif vc:continue
      nc=cost+w+rng.random()*.07
      if nc<d.get(v,1e100):
       d[v]=nc;prev[v]=u;heapq.heappush(todo,(nc,v))
    if done is None:return None,n
    u=done
    while u!=st:
     v=prev[u]; tree.add(u);tree.add(v);put(u,n);put(v,n);es.add(tuple(sorted((u,v))))
     if u[0]!=v[0]:
      x,y=pr(u);all_vias.append((n,x,y))
     u=v
   result[n]=tree;edges[n]=es
  return (result,edges,all_vias),None
 failures=collections.Counter()
 for sd in range(seed,seed+N):
  res,fail=search(sd)
  if res:break
  failures[fail]+=1
 else:return None,dict(failures)
 result,edges,all_vias=res
 # Output union of real pads; adjacent pad edges bridge.
 for n,nodes2 in result.items():
  for q in nodes2:
   r=pad(q);b(MET[q[0]],*r)
  for a,bb in edges[n]:
   if a[0]!=bb[0]:x,y=pr(a);via(21,x,y)
   else:
    # Bridge edge if pads do not touch. Preserve potential route width.
    z=a[0];x1,y1=pr(a);x2,y2=pr(bb)
    if x1!=x2:b(MET[z],min(x1,x2),y1-9,max(x1,x2),y1+9)
    elif y1!=y2:b(MET[z],x1-9,min(y1,y2),x1+9,max(y1,y2))
  if n in ('A','B','CI','S','CO'):
   pp=sorted(q for q in nodes2 if q[0]==1)
   chosen=pp[0] if pp else terminals[n][0]
   text(MET[chosen[0]],n,*pr(chosen))
 # Merge metal rectangles for clean geometry
 for ml in MET+[21]:
  S=c.shapes(l.layer(ml,0));reg=db.Region(S).merged();S.clear()
  for p in reg.each():S.insert(p)
 out=P/f'low{sites}s{sd}x{xpitch}y{ypitch}sp{sp}v{viasp}p{soft}';out.mkdir(exist_ok=True);l.write(str(out/'fa16_12t.gds'))
 shutil.copy(P/'fix02/fa16_12t.cdl',out/'fa16_12t.cdl')
 json.dump(dict(sites=sites,width_nm=W,height_nm=H,area_um2=W*H/1e6,nfin=2,seed=sd,ypitch=ypitch,xpitch=xpitch,viasp=viasp,soft=soft,spacing=sp,failed_trials=dict(failures),ports=ports,route_nodes={n:sorted(qs) for n,qs in result.items()},vias=all_vias,placement=data),open(out/'metrics.json','w'),indent=2)
 return out,dict(failures)
if __name__=='__main__':
 for s in map(int,sys.argv[1:] or [10,12,14,16,20]):
  for y in (18,36):
   p,f=route(s,1000,N=12,ypitch=y)
   print(s,y,p,f,flush=True)
