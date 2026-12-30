#!/usr/bin/env python3
"""Transcription of actual Fig.1–3 from Bhau/Savani 2025 NUJET companion paper.
Not the five designs in 2026 Integration. MOS tuple D,G,S,body; D/S chosen by
drawing orientation, all body ties shown explicitly. 2 Fin from text p.5;
L/VT adapted to ASAP7 LVT, not exact 18nm model.
"""
import itertools,json
from pathlib import Path
R=Path(__file__).resolve().parent
# Fig 1 module 1
core=[
('P1','BB','B','VDD','VDD'),('N1','BB','B','VSS','VSS'),
('P2','H','B','A','VDD'),('N2','H','BB','A','VSS'),
('P3','H','A','B','VDD'),('N3','H','A','BB','VSS'),
('N4','HB','A','B','VSS'),('N5','HB','B','A','VSS'),
('P4','HB','BB','A','VDD'),('P5','HB','A','T','VDD'),('P6','T','B','VDD','VDD'),
]
# Fig 1 module 2 actual Cin inverter (P7,N6); for Fig2/3 p names in diagram
# duplicate P6. Unique labels used here independent of naming collision.
inv=[('P7','CIB','CI','VDD','VDD'),('N6','CIB','CI','VSS','VSS')]
# Fig. 2 (0->1): sum positive, carry inverted. Fig. 3 (1->0): CI is inverted
# physical port; CIB is logical carry. Same M1/M2 devices, mux data differ.
def gates(mode):
    sum_hb,sum_h=('CI','CIB') if mode in ['00','01'] else ('CIB','CI')
    co_hb,co_h=('BB','CIB') if mode=='01' else ('B','CIB') if mode=='10' else ('B','CI')
    return [
    ('P8','S','H',sum_hb,'VDD'),('N7','S','HB',sum_hb,'VSS'),
    ('P9','S','HB',sum_h,'VDD'),('N8','S','H',sum_h,'VSS'),
    ('P10','CO','H',co_hb,'VDD'),('N9','CO','HB',co_hb,'VSS'),
    ('P11','CO','HB',co_h,'VDD'),('N10','CO','H',co_h,'VSS')]
def rows(mode):return core+inv+gates(mode)

def settle(dev,word):
    """Ideal on/off transistor graph with unknown internal states; derive
    connected components, reject conflicting known source drivers, propagate.
    Not analog simulation."""
    known={'VDD':1,'VSS':0,'A':word[0],'B':word[1],'CI':word[2]}
    nodes=set(n for _,d,g,s,b in dev for n in (d,g,s,b))
    val=known.copy()
    for _ in range(20):
        parents={n:n for n in nodes}
        def f(x):
            while parents[x]!=x:x=parents[x]
            return x
        for name,d,g,s,b in dev:
            if g in val and val[g]==(0 if name.startswith('P') else 1):
                parents[f(d)]=f(s)
        values={}
        for n,v in known.items():
            if f(n) in values and v!=values[f(n)]:
                raise ValueError(f'ideal short: {word} {n}')
            values[f(n)]=v
        nxt={n:values[f(n)] for n in nodes if f(n) in values}
        if nxt==val:return nxt
        val=nxt
    raise RuntimeError(f'ideal solve did not converge {word}')
report={}
for mode in ['00','01','10']:
    name='FTGHFA21_'+mode;dev=rows(mode)
    assert len(dev)==21 and len({n for n,*_ in dev})==21
    spice=['* Fig. 1/2/3 in open Bhau/Savani NUJET 2025; source doi unavailable; mode '+mode,
        '.SUBCKT '+name+' A B CI S CO VDD VSS']
    cdl=spice.copy()
    for label,d,g,s,b in dev:
        m='pmos_lvt' if label.startswith('P') else 'nmos_lvt'
        spice.append(f'X{label} {d} {g} {s} {b} {m} l=20n nfin=2')
        cdl.append(f'M{label} {d} {g} {s} {b} {m} L=20n W=54n NFIN=2')
    spice.append('.ENDS '+name);cdl.append('.ENDS '+name)
    (R/f'{name}.sp').write_text('\n'.join(spice)+'\n')
    (R/f'{name}.cdl').write_text('\n'.join(cdl)+'\n')
    records=[]
    for word in itertools.product([0,1],repeat=3):
        act=settle(dev,word)
        a,b,ci=word;logicalci=1-ci if mode=='10' else ci
        expectS=(a+b+logicalci)%2
        expectC=int(a+b+logicalci>=2)^(mode=='01')
        assert (act['S'],act['CO'])==(expectS,expectC),(mode,word,act,expectS,expectC)
        records.append({'input':word,'S_C':[act['S'],act['CO']],'H_HB':[act['H'],act['HB']]})
    report[mode]={'devices':len(dev),'truth_cases':records,'status':'8/8 ideal conduction logic pass; not analog'}
(R/'truth.json').write_text(json.dumps(report,indent=2))
print({m:(len(r['truth_cases']),r['status']) for m,r in report.items()})
