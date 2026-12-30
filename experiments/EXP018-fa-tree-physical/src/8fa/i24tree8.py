# Same polarity-aware 8FA arithmetic, 5 native positive-restoration inverters.
from pathlib import Path
import sys,json
src=(Path(__file__).parent/'build.py').read_text().split('for fn in (r16,i24):')[0];exec(src)
c=l.create_cell('I24_TREE8')
ports=[f'{n}{i}' for i in range(4) for n in 'ABCD'];outs=[f'U{i}' for i in range(5)]+[f'V{i}' for i in range(1,5)]
keep=set(ports+outs+['VDD','VSS']);x=0;meta=[];inst=[]
def add(name,pin,W):
 global x
 p=x;inst.append((name,pin))
 place(c,lib,name,x,0,{k:v for k,v in pin.items() if v in keep and not (k=='B' and v=='VDD')});x+=W
 place(c,lib,'TAPCELL_ASAP7_75t_R',x,0,pw);x+=108
 return p
F=[];DINV=[];G=[]
for i in range(4):
 F.append(add(FA,{'A':f'A{i}','B':f'B{i}','CI':f'C{i}','SN':f'MN{i}','CON':f'KN{i+1}',**pw},756))
for i in range(4):
 DINV.append(add(INV,{'A':f'D{i}','Y':f'DN{i}',**pw},162))
for i in range(4):
 G.append(add(FA,{'A':f'MN{i}','B':f'KN{i}' if i else 'VDD','CI':f'DN{i}','SN':f'U{i}','CON':f'V{i+1}',**pw},756))
I=add(INV,{'A':'KN4','Y':'U4',**pw},162)
idx=0
def route(net,pts):
 global idx
 Y=400+80*idx;idx+=1;stagewire(c,pts,Y);meta.append(dict(net=net,points=pts,Y=Y))
for i in range(4):
 route(f'MN{i}',[(1,F[i]+333,216),(2,G[i]+141,189)])
 route(f'KN{i+1}',[(2,F[i]+290,81),(2,G[i+1]+189,153)] if i<3 else [(2,F[i]+290,81),(1,I+47,135)])
 route(f'DN{i}',[(1,DINV[i]+135,117),(2,G[i]+249,117)])
# K0 inverted = VDD; tie physical B pin to VDD top rail using M3/M4 channel.
route('KN0_VDD',[(2,G[0]+189,153),(1,G[0]+81,270)])
flatten_cdl([INPUTS/'75t_FA.cdl',INPUTS/'75t_INV.cdl'],None,inst,c.name);p=D/(c.name+'.cdl');s=p.read_text().splitlines();s[0]='.SUBCKT '+c.name+' '+' '.join(ports+outs+['VDD','VSS']);p.write_text('\n'.join(s)+'\n')
props=db.SaveLayoutOptions();props.select_this_cell(c.cell_index());l.write(str(D/(c.name+'.gds')),props);(D/(c.name+'_placement.json')).write_text(json.dumps(meta,indent=2))
