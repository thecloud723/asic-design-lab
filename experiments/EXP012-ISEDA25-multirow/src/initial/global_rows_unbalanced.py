import itertools, json, time, collections, heapq, pathlib, math
import placement as p
P=pathlib.Path(__file__).parent
T=p.T
SUPPLY={'VDD','VSS'}
ids=tuple(range(1,9))
subsets=[x for k in range(2,7) for x in itertools.combinations(ids,k)]
comp={x:tuple(i for i in ids if i not in x) for x in subsets}
def ns(pin_map):
 return {k:v for k,v in pin_map.items() if k not in SUPPLY}
def add_pin(ports,n,x,y):
 if n not in SUPPLY: ports[n].add((x,y))
def actual_ports(pp,nn,row):
 """Each unique routable gate/diffusion access point of existing FA GDS generator."""
 mirror=lambda y:y if row==0 else 432-y
 ports=collections.defaultdict(set)
 for kind,arr in [('P',pp),('N',nn)]:
  for k,(name,g,l,r) in arr.items():
   x=54*k
   add_pin(ports,g,x+27,mirror(108))
   y=mirror(180 if kind=='P' else 36)
   add_pin(ports,l,x,y); add_pin(ports,r,x+54,y)
 return ns(ports)
def metric(row0,row1):
 a,b=row0[1:],row1[1:]
 port0=actual_ports(*a,0);port1=actual_ports(*b,1)
 points=collections.defaultdict(set)
 for k,v in port0.items():points[k]|=v
 for k,v in port1.items():points[k]|=v
 xspan=sum(max(x for x,y in pts)-min(x for x,y in pts) for pts in points.values())
 yspan=sum(max(y for x,y in pts)-min(y for x,y in pts) for pts in points.values())
 hpwl=xspan+yspan
 cross=len(set(port0)&set(port1))
 samecol=sum(1 for k,g in {k:t[1] for arr in a for k,t in arr.items()}.items() if any(k==kk and g==t[1] for arr in b for kk,t in arr.items()))
 return hpwl,yspan,xspan,cross,samecol
def bound(subset,kind):
 # graph-components/even-degree accounting: min number of trails and DDBs.
 adj=collections.defaultdict(set);deg=collections.Counter()
 for i in subset:
  g,l,r=T[kind+str(i)]
  adj[l].add(r);adj[r].add(l);deg[l]+=1;deg[r]+=1
 roots=set(adj);trails=0
 while roots:
  active={roots.pop()};compn=set()
  while active:
   v=active.pop();compn.add(v)
   for w in adj[v]&roots:roots.remove(w);active.add(w)
  trails+=max(1,sum(deg[v]%2 for v in compn)//2)
 return len(subset)+2*(trails-1)
def variants(ids,ncols):
 paths=[];n=len(ids)
 for perm in itertools.permutations(ids):
  for ors in itertools.product((0,1),repeat=n):
   ts=[]
   for i,o in zip(perm,ors):
    g,l,r=T[i]
    if o:l,r=r,l
    ts.append((i,g,l,r))
   for pos in itertools.combinations(range(1,ncols-1),n):
    ok=all((pos[i+1]-pos[i]==1 and ts[i][3]==ts[i+1][2]) or pos[i+1]-pos[i]>=3 for i in range(n-1))
    if ok: paths.append(({a:t for a,t in zip(pos,ts)},sum(pos[i+1]-pos[i]>1 for i in range(n-1))))
 return paths
def run(ncols,cap=1200):
 t=time.time()
 allp={x:variants(['P'+str(i) for i in x],ncols) if bound(x,'P')<=ncols-2 and bound(comp[x],'P')<=ncols-2 else [] for x in subsets}
 alln={x:variants(['N'+str(i) for i in x],ncols) if bound(x,'N')<=ncols-2 and bound(comp[x],'N')<=ncols-2 else [] for x in subsets}
 rc={}
 def row(P,N):
  key=P,N
  if key in rc:return rc[key]
  # exact gate alignment in same row; valid paths comply with DDB slot spacing
  a=[]
  for pp,pb in allp[P]:
   for nn,nb in alln[N]:
    common=set(pp)&set(nn)
    if any(pp[k][1]!=nn[k][1] for k in common):continue
    a.append(((pb+nb,-len(common)),pp,nn))
  rc[key]=a
  return a
 out=[];nr=0;valid_assignments=0;tested_assignments=0;fixed=0;seq=0
 for P0 in subsets:
  if 1 not in P0: continue  # remove global row swap symmetry, since top/bottom mirror
  P1=comp[P0]
  for N0 in subsets:
   N1=comp[N0]
   tested_assignments+=1
   if any(bound(s,k)>ncols-2 for s,k in [(P0,'P'),(P1,'P'),(N0,'N'),(N1,'N')]):continue
   al,bl=row(P0,N0),row(P1,N1)
   if not al or not bl:continue
   valid_assignments+=1
   nr+=len(al)*len(bl)
   for a in al:
    for b in bl:
     hpwl,yspan,xspan,cross,gs=metric(a,b)
     s=(hpwl,yspan,cross,-gs,a[0][0]+b[0][0])
     cand={'cols':ncols,'rows':[a,b],'assignment':[list(P0),list(N0)],'score':s,'hpwl_nm':hpwl,'yspan_nm':yspan,'xspan_nm':xspan,'crossnet':cross,'interrow_gate_colocation_proxy':gs}
     seq+=1
     item=(tuple(-v for v in s),seq,cand)
     if len(out)<cap:heapq.heappush(out,item)
     elif item[0]>out[0][0]:heapq.heapreplace(out,item)
 result=[x[2] for x in sorted(out,reverse=True,key=lambda z:z[0])]
 base=json.load(open(P/'inputs/placement.json'))
 bb=[]
 for ar in base['rows']:
  bb.append((ar[0],{int(k):v for k,v in ar[1].items()},{int(k):v for k,v in ar[2].items()}))
 bmet=metric(*bb)
 info={'ncols':ncols,'tested_assignments':tested_assignments,'valid_assignments':valid_assignments,'exact_row_layout_pairs':nr,
       'elapsed_s':time.time()-t,'best': result[:1], 'baseline_same_metric': bmet}
 print(json.dumps(info),flush=True)
 return info,result
if __name__=='__main__':
 stats=[]
 import sys
 for n in map(int,sys.argv[1:] or [7,8]):
  info,result=run(n)
  stats.append(info)
  (P/f'candidates_ub{n}.json').write_text(json.dumps(result))
 (P/'row_enum_ub_summary.json').write_text(json.dumps(stats,indent=2))
