import gen_shift_route as g, pathlib,json,copy,itertools,collections
P=pathlib.Path('.')
def edges(d):
 return {n:{tuple(sorted((tuple(a),tuple(b)))) for a,b in es} for n,es in json.load(open(d/'route.json'))['edges'].items()}
def paths(e):return {n:set(itertools.chain.from_iterable(es)) for n,es in e.items()}
def verify(e):
 ps=paths(e); return not any(v&w for a,v in ps.items() for b,w in ps.items() if a!=b)
variants=[p for p in P.glob('v10s440*') if p.is_dir() and (p/'drc.lyrdb').exists()]
base=P/'v10s1301917o0f0p80r0m2e14.5_mrsoft'
src=edges(base);d=json.load(open(base/'placement.json'));g.data=d
sc=[]
import xml.etree.ElementTree as E
for v in variants:
 n=len(E.parse(v/'drc.lyrdb').findall('.//items/item'))
 e=edges(v); ch={k:v1 for k,v1 in e.items() if v1 !=src[k]}
 if n<=15:sc.append((n,v,ch))
sc.sort(key=lambda x:x[0]);res=[];seen=set();k=0
for (n,v,a),(m,u,b) in itertools.combinations(sc,2):
 if set(a)&set(b):continue
 e=src|a|b
 if not verify(e):continue
 ident=repr({n:sorted(v) for n,v in sorted(e.items())})
 if ident in seen:continue
 seen.add(ident)
 g.ROUTE=(paths(e),e);r=g.work(10,6100000+k,1,0,0,False,80,14.5)
 (r/'route.json').write_text(json.dumps({'paths':{n:list(v) for n,v in paths(e).items()},'edges':{n:list(v) for n,v in e.items()}}))
 (r/'placement.json').write_text(json.dumps(d,indent=2));(r/'combined.json').write_text(json.dumps({'a':str(v),'b':str(u),'changed_nets':sorted(set(a)|set(b))},indent=2))
 print(r.name,n,m,str(v),str(u),flush=True);k+=1
 if k>=12:break
