"""Transcribe author thesis Fig 4.2 (PDF p47), physical pairs per Fig 4.3/p49.
P/N12 source, drain and gate tied to SB; bodies conventional PMOS=VDD, NMOS=VSS.
P/N11 duplicate bridge P/N8. All ASAP7 devices approximated by RVT 2-fin,
no claim of TSMC 16 nm reproduction.
"""
from pathlib import Path
import itertools, json, re
P=Path(__file__).resolve().parent
# P/N symmetric core carried by CB and sum SB
p=[
('P1','A','VDD','pab'), ('P2','B','pab','CB'),
('P3','A','VDD','pcab'), ('P4','B','VDD','pcab'), ('P5','CI','pcab','CB'),
('P6','B','VDD','psl'), ('P7','CB','psl','SB'), ('P8','A','psl','psr'),
('P9','CB','VDD','psr'), ('P10','CI','psr','SB'), ('P11','A','psl','psr'), ('P12','SB','SB','SB'),
('IP1','SB','VDD','S'), ('IP2','CB','VDD','CO'), ('IP3','SB','VDD','S'), ('IP4','CB','VDD','CO'),
]
def to_n(x):
 name,g,s,d=x
 return (name.replace('P','N'),g,s.replace('VDD','VSS').replace('p','n'),d.replace('VDD','VSS').replace('p','n'))
n=list(map(to_n,p))
def devices(physical=True):
 return p+n if physical else [x for x in p+n if x[0] not in ('IP3','IP4','IN3','IN4')]
# 1992 Zhuang-Hu TFA (same previously used EXP007 topology)
tfa16=[
('P1','B','VDD','BB'),('N1','B','VSS','BB'),
('P2','B','A','H'),('N2','BB','A','H'),
('P3','A','B','H'),('N3','A','BB','H'),
('P4','H','VDD','HB'),('N4','H','VSS','HB'),
('P5','H','CI','S'),('N5','HB','CI','S'),
('P6','CI','H','S'),('N6','CI','HB','S'),
('P7','HB','CI','CO'),('N7','H','CI','CO'),
('P8','H','B','CO'),('N8','HB','B','CO')]
def pmos(x):return x[0].startswith(('P','IP'))
def write(name,ts):
 lines=['* Fig 4.2 inferred topology; RVT NFIN=2 adaptation, NOT original TSMC data', '.subckt '+name+' A B CI S CO VDD VSS']
 cdl=lines.copy()
 for x in ts:
  id,g,s,d=x; body='VDD' if pmos(x) else 'VSS'; kind='pmos' if pmos(x) else 'nmos'
  lines.append(f'X{id} {d} {g} {s} {body} {kind}_rvt l=20n nfin=2')
  cdl.append(f'M{id} {d} {g} {s} {body} {kind}_rvt l=20n nfin=2')
 lines.append('.ends '+name);cdl.append('.ends '+name)
 (P/(name+'.sp')).write_text('\n'.join(lines)+'\n')
 (P/(name+'.cdl')).write_text('\n'.join(cdl)+'\n')
# truth-table switch search: all transitive connected components with known rail and input voltages.
# CB drives SB; solve CB then SB then inverter outputs. For receiver nodes CB/SB when no rail resolved fail.
def resolve(x,known,ts):
 g={x:set() for x in set(known)|set(sum(([t[2],t[3]] for t in ts),[]))}
 for t in ts:
  name,gate,s,d=t
  if gate in known and known[gate] == (0 if pmos(t) else 1):
   g[s].add(d);g[d].add(s)
 reach={x};remain=[x]
 while remain:
  q=remain.pop()
  for z in g[q]-reach:reach.add(z);remain.append(z)
 vals={known[k] for k in reach if k in known}
 assert len(vals)==1,(x,known,reach,vals)
 return vals.pop()
proof=[]
for A,B,CI in itertools.product((0,1),repeat=3):
 v={'A':A,'B':B,'CI':CI,'VDD':1,'VSS':0}
 for o in ('CB','SB','CO','S'):v[o]=resolve(o,v,devices())
 assert v['CO']==int(A+B+CI>=2) and v['S']==(A+B+CI)%2
 proof.append({k:v[k]for k in ('A','B','CI','CB','SB','CO','S')})
(P/'truth_table.json').write_text(json.dumps(proof,indent=2))
print('Switch-level:',len(proof),'of 8 passed, no output floating/contended.')
write('YANG26_PHYS32',devices())
write('YANG26_PHYS28',devices(False))
write('TFA16',tfa16)
# source figure shows exact core order P3 P1 P2 P5 P4 P6 P8 P11 P7 P12 P10 P9.
# Align both rows and ensure contiguous diffusions; paired output inverters
# ordered by same gate to share VDD/GND, matching the figure's right-side Cout/Sum grouping.
order=['P3','P1','P2','P5','P4','P6','P8','P11','P7','P12','P10','P9','IP2','IP4','IP1','IP3']
def chain(ts,order):
 m={t[0]:t for t in ts}
 for start in m[order[0]][2:]:
  path=[start];result={}
  for i,dev in enumerate(order):
   name,gate,a,b=m[dev]
   if path[-1]==a:out=b
   elif path[-1]==b:out=a
   else:break
   result[i+1]=[name,gate,path[-1],out];path.append(out)
  if len(path)==len(order)+1: return path,result
 raise ValueError('No continuous chain')
pp,pa=chain(p,order);nn,na=chain(n,[s.replace('P','N') for s in order])
assert [t[1]for t in pa.values()]==[t[1]for t in na.values()]
pl={'cols':18,'rows':[[[0,-16],pa,na]]}
(P/'placement.json').write_text(json.dumps(pl,indent=2))
(P/'euler_paths.json').write_text(json.dumps({'gate_order':[t[1]for t in pa.values()],'P':pp,'N':nn,'P_devices':list(pa.values()),'N_devices':list(na.values())},indent=2))
print('16 aligned gates, 17 contiguous diffusion nodes per row:', pp, nn)
