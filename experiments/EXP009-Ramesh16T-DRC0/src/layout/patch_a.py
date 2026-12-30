import gen_fixed as g, json,copy
from pathlib import Path
d=json.load(open('route_dump.json'));ps={n:set(map(tuple,p)) for n,p in d['paths'].items()};es={n:set(tuple(sorted((tuple(a),tuple(b)))) for a,b in ee) for n,ee in d['edges'].items()}
n='A';old={(1,11,4),(1,11,6)}
ps[n]-=old;es[n]={e for e in es[n] if not any(p in old for p in e)}
for x in (9,10,11):ps[n].add((0,x,4))
for x in (9,10):es[n].add(((0,x,4),(0,x+1,4)))
ps[n].add((1,9,4));es[n]|={((0,9,4),(1,9,4)),((1,9,4),(1,9,6))}
g.ROUTE=(ps,{n:es.get(n,set()) for n in ps});r=g.work(10,1301411,1,0,0,False,40,14.5);Path(r/'changes.json').write_text(json.dumps({'manual':'A M2 y72 extended to x243, via x297/72 and x297/108 removed, M3 joined existing A at x243 y108'},indent=2));print(r)
