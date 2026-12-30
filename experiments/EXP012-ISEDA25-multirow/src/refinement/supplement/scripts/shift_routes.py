import gen_shift_route as g, pathlib,json,copy,itertools,random,collections,math
P=pathlib.Path('.')
def edges(r):
 return {n:{tuple(sorted((tuple(a),tuple(b)))) for a,b in es} for n,es in r['edges'].items()}
def paths(e):
 return {n:{p for ed in es for p in ed} for n,es in e.items()}
def move(e,n,x,y,dx,w):
 # only move one connected vertical M3 segment, preserve every terminal
 es=e[n];nodes={p for ed in es for p in ed if p[0]==1 and p[1]==x}
 seed=(1,x,y)
 if seed not in nodes:return None
 comp={seed}
 while True:
  more={p for a,b in es if a[0]==b[0]==1 for p,q in ((a,b),(b,a)) if q in comp}
  if more<=comp:break
  comp|=more
 if not (1<=x+dx<w*2-3):return None
 # Internal nodes are translated, horizontal wires at neighboring layers extended.
 e2={k:set(v) for k,v in e.items()};out=set()
 sub=lambda p:(p[0],p[1]+dx,p[2]) if p in comp else p
 for a,b in es:
  if a in comp and b in comp:out.add(tuple(sorted((sub(a),sub(b)))))
  elif a in comp or b in comp:
   a,b=(a,b) if a in comp else (b,a)
   if b[0] not in (0,2):return None
   c=(b[0],b[1]+dx,b[2]);out.add(tuple(sorted((sub(a),c))))
   for k in range(min(b[1],c[1]),max(b[1],c[1])):
    out.add(tuple(sorted(((b[0],k,b[2]),(b[0],k+1,b[2])))))
  else:out.add((a,b))
 e2[n]=out
 # Reject nodes shared by other nets; conservative check exact geometrical trace overlap
 ps=paths(e2);a=ps[n]
 if any(a&v for k,v in ps.items() if k!=n):return None
 return e2
def score(e):
 # Estimate each rule from actual geometry: each route box/metal nodes, vias exact center dimensions.
 p=paths(e); vias=collections.defaultdict(set)
 for n,es in e.items():
  for a,b in es:
   if a[0]!=b[0]:vias[a[0]].add((a[1],a[2]))
 vc=0
 for z,v in vias.items():
  vw,vh=g.via_wh[z]
  for a,b in itertools.combinations(v,2):
   dx=abs(a[0]-b[0])*27-vw;dy=abs(a[1]-b[1])*18-vh
   if max(dx,dy)<18 if dx<=0 or dy<=0 else math.hypot(dx,dy)<23:
    vc+=1
 # compare endpoint geometry for M3 and M4
 def ranges(n,z):
  fixed=collections.defaultdict(set)
  for zz,x,y in p[n]:
   if zz==z:fixed[y if z%2==0 else x].add(x if z%2==0 else y)
  boxes=[]
  step=1 if z%2==0 else 2
  for f,vals in fixed.items():
   a=b=None
   for v in sorted(vals):
    if a is None:a=b=v
    elif v==b+step:b=v
    else:
     boxes.append((f,a,b));a=b=v
   if a is not None:boxes.append((f,a,b))
  return boxes
 m3=m4=0; overlaps=0
 for n1,n2 in itertools.combinations(p,2):
  for z in range(4):
   ww=g.widths[z];end=[14.5,17,24,24][z]
   for (f,a,b),(f2,a2,b2) in itertools.product(ranges(n1,z),ranges(n2,z)):
    if z%2==0:
     dx=max(a,a2)*27-min(b,b2)*27-2*end
     dy=abs(f-f2)*18-ww
    else:
     dy=max(a,a2)*18-min(b,b2)*18-2*end
     dx=abs(f-f2)*27-ww
    if dx<0 and dy<0:overlaps+=1
    if z==1:
     if math.hypot(max(0,dx),max(0,dy))<20:m3+=1
    if z==2 and dy<=0 and dx<40:m4+=1
 return (overlaps,vc*2+m3+m4*2,vc,m3,m4,sum(map(len,p.values())))
def write(e,w,s,d,base):
 p=paths(e);g.data=d;g.ROUTE=(p,e)
 r=g.work(w,s,1,0,0,False,80,14.5)
 (r/'route.json').write_text(json.dumps({'paths':{n:list(v) for n,v in p.items()},'edges':{n:list(v) for n,v in e.items()}}))
 (r/'placement.json').write_text(json.dumps(d,indent=2))
 m=json.load(open(r/'metrics.json'));m['shift']=base;m['score']=score(e);(r/'metrics.json').write_text(json.dumps(m,indent=2))
 return r
sources=[
('v9s1000390o0f0p100r0m2e14.5',[('S',8,20),('S',12,20),('S',12,14),('CI',9,18),('H',11,18),('H',11,16),('HB',7,18),('BB',6,8),('B',5,6),('A',7,6),('H',5,14),('HB',10,16)]),
('v10s1301917o0f0p80r0m2e14.5_mrsoft',[('A',3,20),('H',4,22),('BB',5,18),('A',6,20),('HB',9,8),('B',10,10),('B',2,12),('B',3,12),('CI',10,4),('H',11,6),('CO',12,6)])]
for n,plans in sources:
 e=edges(json.load(open(P/n/'route.json')));w=json.load(open(P/n/'metrics.json'))['sites'];d=json.load(open(P/n/'placement.json'));s0=score(e)
 print('base',n,s0,flush=True)
 first=[]
 for net,x,y in plans:
  for dx in (-2,-1,1,2):
   m=move(e,net,x,y,dx,w)
   if m:
    s=score(m)
    if s<=s0:first.append((s,[(net,x,y,dx)],m))
 first.sort(key=lambda q:q[0]);print('first',[(s,plan) for s,plan,m in first[:8]],flush=True)
 allv=first[:]
 for s,plan,m in first[:8]:
  for net,x,y in plans:
   for dx in (-2,-1,1,2):
    if net==plan[0][0]:continue
    m2=move(m,net,x,y,dx,w)
    if m2:
     ss=score(m2)
     if ss<s:allv.append((ss,plan+[(net,x,y,dx)],m2))
 allv.sort(key=lambda q:q[0]);seen=set();k=0
 for s,plan,m in allv:
  ident=repr({n:sorted(v) for n,v in sorted(m.items())})
  if ident in seen:continue
  seen.add(ident);r=write(m,w,5500000+w*10000+k,d,{'base':n,'net_shift':plan});print(r.name,s,plan,flush=True);k+=1
  if k>=12:break
