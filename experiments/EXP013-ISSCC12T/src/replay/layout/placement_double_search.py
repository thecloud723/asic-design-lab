from pathlib import Path
import json,itertools,sys,collections
p=Path(__file__).resolve().parent
mode=sys.argv[1] if len(sys.argv)>1 else 'normal'
src=p.parent/'results'/f'isscc12t_{mode}'/'pex.sp'
T={'P':[],'N':[]}
for l in src.read_text().splitlines():
 if l.startswith('X'):
  n,d,g,s,body,typ,*opt=l.split();T[typ[0].upper()].append((n,g,s,d))
def v(row):
 out=collections.defaultdict(list)
 for perm in itertools.permutations(row):
  for bs in itertools.product([0,1],repeat=len(perm)):
   a=tuple((i,g,d if o else s,s if o else d) for (i,g,s,d),o in zip(perm,bs))
   gs=tuple(t[1] for t in a); gaps=tuple(int(a[i][3]!=a[i+1][2]) for i in range(len(a)-1))
   out[gs].append((gaps,a))
 return out
def solve(p,n):
 pv,nv=v(p),v(n);out=[]
 for gs in pv.keys()&nv.keys():
  for (pg,pa),(ng,na) in itertools.product(pv[gs],nv[gs]):
   pos=[1]
   for a,b in zip(pg,ng):pos.append(pos[-1]+1+2*(a or b))
   w=pos[-1]+3
   out.append(((w,sum(pg)+sum(ng)),dict(zip(pos,pa)),dict(zip(pos,na))))
 out.sort(key=lambda x:x[0]);return out[:40]
z=[]
for pidx in itertools.combinations(range(6),3):
 for nidx in itertools.combinations(range(6),3):
  P=[T['P'][i] for i in pidx];N=[T['N'][i] for i in nidx]
  if collections.Counter(t[1] for t in P)!=collections.Counter(t[1] for t in N):continue
  a=solve(P,N);b=solve([t for i,t in enumerate(T['P']) if i not in pidx],[t for i,t in enumerate(T['N']) if i not in nidx])
  for aa,bb in itertools.product(a,b):
   sc=(max(aa[0][0],bb[0][0]),aa[0][1]+bb[0][1],aa[0][0]+bb[0][0])
   z.append((sc,aa,bb))
z.sort(key=lambda x:(x[0],str(x[1]),str(x[2])))
z=z[:1000];print('placements',len(z),'minscore',z[0][0]);ds=[];seen=set()
for sc,a,b in z:
 key=str((a,b))
 if key in seen:continue
 seen.add(key);ds.append({'cols':sc[0],'rows':[a,b]})
(p/'placements_double.json').write_text(json.dumps(ds,indent=2))
(p/'placement_double.json').write_text(json.dumps(ds[0]))
