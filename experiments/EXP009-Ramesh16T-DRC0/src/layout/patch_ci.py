import gen_fixed as g,json,sys
from pathlib import Path
src=Path(sys.argv[1]);d=json.load(open(src/'route.json'));ps={n:set(map(tuple,p)) for n,p in d['paths'].items()};es={n:set(tuple(sorted((tuple(a),tuple(b)))) for a,b in ee) for n,ee in d['edges'].items()}
n='CI';rm={(1,6,14),(1,6,16)}
ps[n]-=rm;es[n]={e for e in es[n] if not any(q in rm for q in e)}
for x in (6,7,8):ps[n].add((0,x,14))
for x in (6,7):es[n].add(((0,x,14),(0,x+1,14)))
ps[n]|={(1,8,14),(1,8,16)}
es[n]|={((0,8,14),(1,8,14)),((1,8,14),(1,8,16)),((1,8,16),(2,8,16))}
g.ROUTE=(ps,{n:es.get(n,set()) for n in ps});r=g.work(10,1303001,1,0,0,False,40,14.5)
(r/'route.json').write_text(json.dumps({'paths':{n:list(p) for n,p in ps.items()},'edges':{n:list(e) for n,e in es.items()},'ports':d['ports']}))
(r/'changes.json').write_text(json.dumps({'parent':str(src),'edit':'Shift CI M3 x162→216 nm, extend actual M2 y252 to new via, use existing CI M4 y288 trunk'},indent=2))
print(r)
