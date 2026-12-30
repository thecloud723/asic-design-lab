from pathlib import Path
import json,sys,os,itertools
import gen_fa270 as gen
here=Path(__file__).parent
orig=json.load(open(here/'placements_spaced.json'))
# A/B normal input. Rename passgate output to SX and add an actual P/N inverter.
cdl=(here.parent/'results/isscc12t_normal_restored/pex.sp').read_text().splitlines()
lines=['.SUBCKT ISSCC12T A B CI S CO VDD VSS']
for l in cdl:
 if l.startswith('X'):
  n,d,g,s,b,typ,*opt=l.split()
  lines.append(f"M{n[1:]} {d} {g} {s} {'VDD' if typ.startswith('p') else 'VSS'} {typ} L=20n NFIN=2")
(here/'ISSCC12T.cdl').write_text('\n'.join(lines+['.ENDS ISSCC12T'])+'\n')
def make(d,position,orient):
 score,pp,nn=d['rows'][0];pp={int(k):[v if v!='S' else 'SX' for v in t] for k,t in pp.items()};nn={int(k):[v if v!='S' else 'SX' for v in t] for k,t in nn.items()}
 if position=='right':
  k=max(pp.keys()|nn.keys())+3
 else:
  pp={k+3:v for k,v in pp.items()};nn={k+3:v for k,v in nn.items()};k=1
 a,b=('S','VDD') if orient else ('VDD','S')
 c,e=('S','VSS') if orient else ('VSS','S')
 pp[k]=['XRESTP','SX',a,b];nn[k]=['XRESTN','SX',c,e]
 sites=max(pp.keys()|nn.keys())+2;return {'cols':sites,'rows':[[[sites,score[1]+2],pp,nn]]}
picked=[]
# Search finite reproducible set with several seeds
for j in [3,0,1,2,4,5,6,7,8,9,10,11,12,13,14,15]:
 d=orig[j]
 for pos,orient in [('right',0),('right',1),('left',0),('left',1)]:
  g=make(d,pos,orient);gen.data=g
  for w in (g['cols'],g['cols']+1):
   seed=170000+j*1000+(0 if pos=='right' else 100)+10*orient+(w-g['cols'])*30
   out=gen.work(w,seed,N=8,strict=1,penalty=50)
   if out:
    # files retain base generator name but contain the 14 device CDL
    (out/'placement14.json').write_text(json.dumps(g,indent=2))
    picked.append(str(out));print('SUCCESS',j,pos,orient,w,out.name,flush=True)
    # check later, ensure enough diversity
   if len(picked)>=30:
    (here/'candidates14.json').write_text(json.dumps(picked));sys.exit(0)
 (here/'candidates14.json').write_text(json.dumps(picked))
print('END',len(picked),flush=True)
