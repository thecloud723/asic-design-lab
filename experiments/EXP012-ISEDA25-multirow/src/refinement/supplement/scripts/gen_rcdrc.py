#!/usr/bin/env python3
import json,random,heapq,itertools,collections,math,sys,pathlib
from klayout import db,lay
P=pathlib.Path(__file__).parent; H=432; CELL='FA16_PTL_12T_R'
data=json.load(open(P/'placement.json')); incumbent={'paths':{},'edges':{}}; RIP={'A','B','CI','S','CO','H','HB','BB'}; M3P=15; M4P=20; HARD=False; FORBID=set(); HARDVIA=False; VH=1.0; MAXZ=4
M=[20,30,40,50,60,70]; VIA=[25,35,45,55,65]; widths=[18,18,24,24,32,32]; via_wh=[(18,18),(18,24),(24,24),(24,32),(32,32)]
ports=collections.defaultdict(list)
def work(sites,seed0,N=80,strict=1,offset=0,flip=False,penalty=18,endcap=14.5):
 W=54*sites; layout=db.Layout();layout.dbu=.00025;c=layout.create_cell(CELL);ports.clear()
 def b(l,x1,y1,x2,y2,dt=0):
  assert x2>x1 and y2>y1,(l,x1,y1,x2,y2)
  c.shapes(layout.layer(l,dt)).insert(db.Box(*[round(v*4) for v in (x1,y1,x2,y2)]))
 def via(l,x,y,w=18,h=18):b(l,x-w/2,y-h/2,x+w/2,y+h/2)
 def text(l,n,x,y):c.shapes(layout.layer(l,251)).insert(db.Text(n,db.Trans(round(x*4),round(y*4))))
 # exact 6T library row height and vertically mirrored row.
 b(100,0,0,W,H);b(12,0,0,W,108);b(13,0,108,W,324);b(1,0,108,W,324);b(12,0,324,W,H)
 for k in range(16):b(2,0,10+27*k,W,17+27*k)
 for k in range(sites):
  x=27+54*k;b(7,x-10,0,x+10,H)
 # 6T reference boundary Gate Cut, local dummy gate cut at row edges.
 for y in [0,216,432]:b(10,0,y-22,W,y+22)
 for y in [108,324]:
  b(10,0,y-23,54,y+23);b(10,W-54,y-23,W,y+23)
 for y,net in [(0,'VSS'),(216,'VDD'),(432,'VSS')]:
  b(16,0,y-8,W,y+8);b(19,0,y-9,W,y+9)
  for x in range(54,W,54):via(18,x,y)
  text(19,net,27,y)
 # gate access local at row center; no split gate needed if two devices align, same signal.
 def port(n,x,y,vy):
  b(19,x-9,min(y,vy)-18,x+9,max(y,vy)+18)
  via(21,x,vy);ports[n].append((0,x//27,vy//18))
 for row,(score,pp,nn) in enumerate(data['rows']):
  mirror=lambda y: y if row==0 else 432-y
  def rect(l,x1,y1,x2,y2):b(l,x1,min(mirror(y1),mirror(y2)),x2,max(mirror(y1),mirror(y2)))
  gates={}
  for kind,arr in [('P',pp),('N',nn)]:
   arr={int(k)+(offset if row==1 else 0):v for k,v in arr.items()}
   if flip and row==1:arr={sites-1-k:(v[0],v[1],v[3],v[2]) for k,v in arr.items()}
   # form contiguous diffusion trails
   seq=[]
   for k,t in sorted(arr.items()):
    if seq and k==seq[-1][0]+1:seq.append((k,t))
    else:
     if seq:draw_group(seq,kind,mirror,rect,port,b,via)
     seq=[(k,t)]
    if k in gates:assert gates[k]==t[1]
    gates[k]=t[1]
   if seq:draw_group(seq,kind,mirror,rect,port,b,via)
  for k,net in sorted(gates.items()):
   x=27+54*k;y=mirror(108); vy=mirror(108)
   rect(16,x-11,97,x+11,119);via(18,x,y)
   port(net,x,y,vy)
 # VSS wire to physically connect outside rails; use dedicated last diffusion-pitch column.
 px=W-54
 for yy in (0,432):
  via(21,px,yy);b(20,px-24,yy-9,px+24,yy+9);via(25,px,yy)
 b(30,px-9,-18,px+9,450)
 # routing lattice
 X=W//27;Y=24
 # Port precheck exact same-layer separation, diff and gate alternate.
 def allowed(k,net,occ):
  z,x,y=k
  if not (0<=z<6 and z < MAXZ and 1<=x<X-3 and 2<=y<Y-1):return False
  if y%2 or (z in (2,4) and y%4):return False
  # M2 and M3 18nm, M4/5 24nm, M6/7 32nm
  if z%2==0:
   h=1 if z<4 else 2; v=1 if z<4 else 2
   offs=((i,j) for i in range(-h,h+1) for j in range(-v,v+1))
  else:
   h=0 if z<5 else 1;v=1 if z==1 else 2
   offs=((i,j) for i in range(-h,h+1) for j in range(-v,v+1))
  return all(occ.get((z,x+i,y+j),net)==net for i,j in offs)
 occ0={}
 for net,pts in ports.items():
  for p in pts:
   if p in occ0 and occ0[p]!=net:return None
   occ0[p]=net
 # use pre-existing port access at known nodes; keep conservative halos for wires
 def try_route(seed):
  rng=random.Random(seed);occ=occ0.copy();paths={};edges=collections.defaultdict(set);usedvia=collections.defaultdict(set)
  for n,ps in incumbent['paths'].items():
   if n in RIP:continue
   paths[n]=set(map(tuple,ps))
   for q in paths[n]:occ[q]=n
   for a,b in incumbent['edges'].get(n,[]):
    a,b=tuple(a),tuple(b);edges[n].add((a,b))
    if a[0]!=b[0]:usedvia[min(a[0],b[0])].add((a[1],a[2]))
  order=[n for n in ports if n in RIP];rng.shuffle(order)
  if seed%3==0:order.sort(key=lambda n:-len(ports[n]))
  elif seed%3==1:order.sort(key=lambda n:len(ports[n]))
  for n in order:
   pts=list(dict.fromkeys(ports[n]));start=pts.pop(rng.randrange(len(pts)));tree={start}
   while pts:
    s=min(pts,key=lambda p:min(abs(p[1]-r[1])+abs(p[2]-r[2])+3*abs(p[0]-r[0]) for r in tree));pts.remove(s)
    if s in tree:continue
    cnt=itertools.count(); pq=[(0,next(cnt),s)];dist={s:0};prev={};done=None
    while pq:
     cost,_,p=heapq.heappop(pq)
     if cost!=dist[p]:continue
     if p in tree:done=p;break
     z,x,y=p
     nb=[]
     if z%2==0:nb += [((z,x+1,y),1),((z,x-1,y),1)]
     else:nb += [((z,x,y+2),2),((z,x,y-2),2)]
     if z>0:nb.append(((z-1,x,y),4+z))
     if z<5:nb.append(((z+1,x,y),5+z))
     for a,w in nb:
      if not allowed(a,n,occ):continue
      if a[0]!=p[0]:
       w*=VH
       vz=min(a[0],p[0]); pos=(p[1],p[2])
       if (n,vz,pos[0],pos[1]) in FORBID:continue
       # Vertical transitions are kept on a legal sparse lattice, independent of net.
       # Actual cut widths and spacing: V2 has 18x24nm and 23nm corner rule.
       # Use 54nm x and 72nm y grid on higher via layers, plus explicit gap.
       if strict and vz==0 and pos[0]%2:continue
       if strict>=2 and vz==0 and pos[1]%4:continue
       vw,vh=via_wh[vz]
       def bad(q):
        if q==pos:return False
        dx=abs(q[0]-pos[0])*27-vw;dy=abs(q[1]-pos[1])*18-vh
        if dx<=0 or dy<=0:return max(dx,dy)<18
        return math.hypot(dx,dy)<(23 if vz==0 else 27)
       count=sum(bad(q) for q in usedvia[vz])
       q=p
       while q in prev:
        old=prev[q]
        if q[0]!=old[0] and min(q[0],old[0])==vz and bad((q[1],q[2])):count+=1
        q=old
       if (HARD or HARDVIA) and count:continue
       w+=penalty*count
      if a[0]==1:
       z1,x1,y1=a
       near=[(1,x1+dx,y1+dy) for dx in [-1,0,1] for dy in [-2,0,2] if dx or dy]
       cntnear=sum(q in occ and occ[q]!=n for q in near)
       if HARD and cntnear:continue
       w+=M3P*cntnear
      if a[0]==2:
       z1,x1,y1=a
       # A 24nm-wide M4 wire with endpoint extension 24nm needs
       # 40nm horizontal separation. Penalize other-net nodes
       # within 3 x-grid steps on the same horizontal route track.
       near=[(2,x1+dx,y1) for dx in range(-3,4) if dx]
       c4=sum(q in occ and occ[q]!=n for q in near)
       if HARD and c4:continue
       w+=M4P*c4
      # special protection: major via landing must stay away from other nets
      nc=cost+w+rng.random()*.001
      if nc<dist.get(a,1e9):dist[a]=nc;prev[a]=p;heapq.heappush(pq,(nc,next(cnt),a))
    if done is None:return None
    p=done
    while p!=s:
     a=prev[p]
     if a[0]!=p[0]:
      vz=min(a[0],p[0]);pos=(p[1],p[2]);vw,vh=via_wh[vz];gap=23 if vz==0 else 0
      
      usedvia[vz].add(pos)
     tree.add(p);occ[p]=n;edges[n].add(tuple(sorted((p,a))));p=a
    tree.add(s);occ[s]=n
   paths[n]=tree
  return paths,edges
 for seed in range(seed0,seed0+N):
  result=try_route(seed)
  if result:break
 else:return None
 paths,edges=result
 route_out={'ports':ports,'paths':{n:list(p) for n,p in paths.items()},'edges':{n:list(e) for n,e in edges.items()}}
 # estimate actual geometric conflicts among all routes, DRC still independently validated
 via_conf=0
 for vz in range(5):
  vv={ (a[1],a[2]) for es in edges.values() for a,b in es if a[0]!=b[0] and a[0]==vz }
  vw,vh=via_wh[vz]
  for q,r in itertools.combinations(vv,2):
   dx=abs(q[0]-r[0])*27-vw;dy=abs(q[1]-r[1])*18-vh
   if (max(dx,dy)<18 if dx<=0 or dy<=0 else math.hypot(dx,dy)<(23 if vz==0 else 27)):via_conf+=1
 m3_conf=0
 for n1,n2 in itertools.combinations(paths,2):
  for z1,x,y in paths[n1]:
   if z1!=1:continue
   m3_conf+=sum((1,x+dx,y+dy) in paths[n2] for dx in [-1,0,1] for dy in [-2,0,2] if dx or dy)

 # maximal trace segments via actual edges, not adjacent nodes of different net.
 for n,pts in paths.items():
  for z,layer in enumerate(M):
   by=collections.defaultdict(set)
   for z1,x,y in pts:
    if z1==z:by[y if z%2==0 else x].add(x if z%2==0 else y)
   ww=widths[z];end=[endcap,17,24,24,28,28][z]
   for fixed,vv in by.items():
    chunks=[];ss=lt=None
    for a in sorted(vv):
     if lt is None:ss=lt=a
     elif a==lt+(1 if z%2==0 else 2):lt=a
     else:chunks.append((ss,lt));ss=lt=a
    if ss is not None:chunks.append((ss,lt))
    for lo,hi in chunks:
     if z%2==0:b(layer,lo*27-end,fixed*18-ww/2,hi*27+end,fixed*18+ww/2)
     else:b(layer,fixed*27-ww/2,lo*18-end,fixed*27+ww/2,hi*18+end)
  for a,bb in edges[n]:
   if a[0]!=bb[0]:
    z,x,y=a;w,h=via_wh[z];via(VIA[z],x*27,y*18,w,h)
  if n in ['A','B','CI','S','CO']:
   _,x,y=ports[n][0];text(20,n,x*27,y*18)
 # Save actual GDS
 out=P/f'v{sites}s{seed}o{offset}f{int(flip)}p{penalty}r{strict}m2e{endcap}_target';out.mkdir(exist_ok=True)
 layout.write(str(out/'fa16_12t.gds')); (out/'route.json').write_text(json.dumps(route_out))
 tlines=['* 16T public circuit Zhuang/Wu','.SUBCKT '+CELL+' A B CI S CO VDD VSS']
 from placement import T
 for name,(g,s,dr) in T.items():
  k='pmos' if name[0]=='P' else 'nmos';body='VDD' if k=='pmos' else 'VSS'
  tlines.append(f'M{name} {dr} {g} {s} {body} {k}_rvt L=20n NFIN=2')
 tlines.append('.ENDS '+CELL);(out/'fa16_12t.cdl').write_text('\n'.join(tlines)+'\n')
 (out/'metrics.json').write_text(json.dumps({'height_nm':H,'width_nm':W,'sites':sites,'area_um2':W*H/1e6,'nfin':2,'seed':seed,'bbox':str(c.dbbox()),'ports':ports,'strict':strict,'offset':offset,'flip':flip,'penalty':penalty,'via2_conflicts':sum(math.hypot(max(0,abs(a[0]-b[0])*27-18),max(0,abs(a[1]-b[1])*18-18))<(18 if a[0]==b[0] or a[1]==b[1] else 23) for a,b in itertools.combinations({(a[1],a[2]) for es in edges.values() for a,b in es if a[0]!=b[0] and min(a[0],b[0])==0},2)),'via_conf':via_conf,'m3_conf':m3_conf,'rip':sorted(RIP),'hard':HARD,'routing_nodes':sum(len(p) for p in paths.values()),'vias':{str(z):sum(1 for es in edges.values() for a,b in es if a[0]!=b[0] and min(a[0],b[0])==z) for z in range(5)}},indent=2))
 # render separately after DRC/LVS
 return out
def draw_group(seq,kind,mir,rect,port,b,via):
 p=kind=='P';ymin,ymax=(135,189) if p else (27,81)
 left=54*seq[0][0];right=54*(seq[-1][0]+1)
 rect(11,left-8,ymin,right+8,ymax)
 d=[(left,seq[0][1][2])]+[(54*(k+1),t[3]) for k,t in seq]
 for i,(x,n) in enumerate(d):
  rect(88,x-12,ymin,x+12,ymax)
  if n in ['VDD','VSS']:
   assert n==('VDD' if p else 'VSS')
   rect(17,x-12,ymin if p else 0,x+12,216 if p else ymax)
  else:
   rect(17,x-12,ymin,x+12,ymax)
   vy=180 if p else 36
   y=mir(vy);via(18,x,y);port(n,x,y,y)
if __name__=='__main__':
 for sites in map(int,sys.argv[1:] or [9,10,11,12,14,16,18,20]):
  print('try',sites,flush=True)
  r=work(sites,300,100)
  if r: print('SUCCESS',r,flush=True);break
