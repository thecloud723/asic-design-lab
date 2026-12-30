import gen_fixed as g,json,sys
from pathlib import Path
src=Path(sys.argv[1]);d=json.load(open(src/'route.json'))
ps={n:set(map(tuple,p)) for n,p in d['paths'].items()};es={n:set(tuple(sorted((tuple(a),tuple(b)))) for a,b in ee) for n,ee in d['edges'].items()}
n='XOR'
# Move the redundant M3/M4/M5 stack at x27,y288 onto the existing XOR M4 branch y216.
rm={(1,1,16),(2,1,16)}
ps[n]-=rm;es[n]={e for e in es[n] if not any(q in rm for q in e)}
for y in (12,14,16):ps[n].add((3,1,y))
for y in (12,14):es[n].add(((3,1,y),(3,1,y+2)))
es[n].add(((2,1,12),(3,1,12)))
g.ROUTE=(ps,{n:es.get(n,set()) for n in ps});r=g.work(10,1303000,1,0,0,False,40,14.5)
(r/'route.json').write_text(json.dumps({'paths':{n:list(p) for n,p in ps.items()},'edges':{n:list(e) for n,e in es.items()},'ports':d['ports']}))
(r/'changes.json').write_text(json.dumps({'parent':str(src),'edit':'Remove XOR via stack at x27 y288, use existing XOR M4 branch x27 y216; extend M5 vertical trunk'},indent=2))
print(r)
