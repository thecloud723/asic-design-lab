import itertools,json
from collections import defaultdict
T={'P1':('B','VDD','BB'),'N1':('B','VSS','BB'),'P2':('B','A','H'),'N2':('BB','A','H'),'P3':('A','B','H'),'N3':('A','BB','H'),'P4':('H','VDD','HB'),'N4':('H','VSS','HB'),'P5':('H','CI','S'),'N5':('HB','CI','S'),'P6':('CI','H','S'),'N6':('CI','HB','S'),'P7':('HB','CI','CO'),'N7':('H','CI','CO'),'P8':('H','B','CO'),'N8':('HB','B','CO')}
def variants(ids,ncols):
 paths=[]
 for perm in itertools.permutations(ids):
  for ors in itertools.product((0,1),repeat=4):
   ts=[]
   for i,o in zip(perm,ors):
    g,l,r=T[i]
    if o:l,r=r,l
    ts.append((i,g,l,r))
   for pos in itertools.combinations(range(1,ncols-1),4): # allow dummy boundary
    ok=True
    for i in range(3):
     gap=pos[i+1]-pos[i]
     if gap==1 and ts[i][3]==ts[i+1][2]:continue
     if gap>=3:continue
     ok=False;break
    if ok:
     arr={p:t for p,t in zip(pos,ts)}
     breaks=sum(pos[i+1]-pos[i]>1 for i in range(3))
     paths.append((arr,breaks))
 return paths
def solve(ids,ncols):
 ps=variants(['P'+str(i) for i in ids],ncols)
 ns=variants(['N'+str(i) for i in ids],ncols)
 best=None
 for p,pb in ps:
  for n,nb in ns:
   common=set(p)&set(n)
   if any(p[k][1]!=n[k][1] for k in common):continue
   # prefer fewer breaks, more matched gate columns, low cross-row distance
   score=(pb+nb,-len(common))
   if best is None or score<best[0]:best=(score,p,n)
 return best
if __name__=='__main__':
 for n in range(7,16):
  a=solve(range(1,5),n);b=solve(range(5,9),n)
  print(n,a,b,flush=True)
  if a and b:
   json.dump({'cols':n,'rows':[a,b]},open('placement.json','w'),indent=2);break
