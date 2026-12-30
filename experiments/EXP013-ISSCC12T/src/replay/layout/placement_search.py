from pathlib import Path
import json,itertools,sys
from collections import defaultdict
root=Path(__file__).resolve().parent
mode=sys.argv[1] if len(sys.argv)>1 else 'normal'
src=root.parent/'results'/f'isscc12t_{mode}'/'pex.sp'
T={'P':[],'N':[]}
lines=['.SUBCKT ISSCC12T A B CI S CO VDD VSS']
for l in src.read_text().splitlines():
 if l.startswith('X'):
  n,d,g,s,body,typ,*opt=l.split()
  T[typ[0].upper()].append((n,g,s,d))
  b='VDD' if typ.startswith('p') else 'VSS'
  lines.append(f'M{n[1:]} {d} {g} {s} {b} {typ} L=20n NFIN=2')
(root/'ISSCC12T.cdl').write_text('\n'.join(lines+['.ENDS ISSCC12T'])+'\n')
def variants(row):
 dic=defaultdict(list)
 for p in itertools.permutations(row):
  gs=tuple(t[1] for t in p)
  for bits in itertools.product(range(2),repeat=len(p)):
   v=tuple((n,g,(d if b else s),(s if b else d)) for (n,g,s,d),b in zip(p,bits))
   gaps=tuple(int(v[i][3]!=v[i+1][2]) for i in range(len(v)-1))
   dic[gs].append((gaps,v))
 # Pareto-prune unique masks; preserve some alternatives for routes
 out={}
 for gs,vs in dic.items():
  unique={}
  for gp,v in vs:
   unique.setdefault(gp,[]).append(v)
  good={gp for gp in unique if not any(all(x<=y for x,y in zip(gg,gp)) and gg!=gp for gg in unique)}
  out[gs]=[(gp,v) for gp in sorted(good) for v in unique[gp][:8]]
 return out
P=variants(T['P']);N=variants(T['N'])
rank=[]
for g in P.keys()&N.keys():
 for (pg,p),(ng,n) in itertools.product(P[g],N[g]):
  gaps=[a or b for a,b in zip(pg,ng)]
  pos=[1]
  for b in gaps:pos.append(pos[-1]+1+b)
  score=(pos[-1]+2,sum(pg)+sum(ng))
  pp={k:t for k,t in zip(pos,p)};nn={k:t for k,t in zip(pos,n)}
  rank.append((score,pp,nn))
rank.sort(key=lambda x:(x[0],str(x[1]),str(x[2])))
out=[];seen=set()
for v in rank:
 s,p,n=v
 key=str((p,n))
 if key in seen:continue
 seen.add(key)
 out.append({'cols':s[0],'rows':[v]})
 if len(out)>120:break
(root/'placements.json').write_text(json.dumps(out,indent=2))
print(mode,'minsites',rank[0][0], 'candidates',len(rank),len(out))
