from pathlib import Path
import re
src=Path('results/ao222_explicit-mapped.v').read_text()
variants={}
for tag,drive in [('n067','xp67'),('n1','x1'),('n15','x1p5'),('n2','x2')]:
    variants[tag]=src.replace('NOR2xp33_ASAP7_75t_R _194_',f'NOR2{drive}_ASAP7_75t_R _194_')
# Only replace six decoder cells; all other mapped gates and all flop/ao instances remain identical.
pattern=r'(?ms)^  \w+ _19[0-5]_ \(.*?^  \);\n'
assert len(re.findall(pattern,src))==6
base=re.sub(pattern,'',src)
def add(tag,wires,gates):
    s=base.replace('  wire [2:0] xp;', '  wire [2:0] xp;\n'+''.join('  wire '+w+';\n' for w in wires))
    # Robustly insert ahead of endmodule, wires at top.
    assert all('wire '+w+';' in s for w in wires)
    variants[tag]=s.replace('endmodule','\n'+gates+'\nendmodule')
def gate(cell,name,**pins):
    return '  '+cell+'_ASAP7_75t_R '+name+' ('+', '.join('.'+k+'('+v+')' for k,v in pins.items())+');\n'
sn,an,bn='_057_','_058_','_000_'
for tag,first,second in [('sym1','NAND3x1','NAND2x1'),('sym2','NAND3x2','NAND2x2')]:
    ws=['ds','dx0','dx1']+[f'dm{i}' for i in range(6)]
    g=gate('INVx1','dec_is',A=sn,Y='ds')+gate('INVx1','dec_ix0',A=an,Y='dx0')+gate('INVx1','dec_ix1',A=bn,Y='dx1')
    terms=[(sn,bn,'dx0'),('ds',bn,an),(sn,'dx1',an),('ds',bn,'dx0'),(sn,'dx1','dx0'),('ds','dx1',an)]
    for i,(a,b,c) in enumerate(terms):g+=gate(first,'dec_t'+str(i),A=a,B=b,C=c,Y='dm'+str(i))
    for i in range(3):g+=gate(second,'dec_o'+str(i),A='dm'+str(2*i),B='dm'+str(2*i+1),Y=f'xp[{i}]')
    add(tag,ws,g)
for tag,drive in [('xor1','x2'),('xor2','x4')]:
    g=gate('XOR2x1','dec_p',A=an,B=sn,Y='dp')+gate('INVx1','dec_np',A='dp',Y='dnp')+gate('XOR2x1','dec_t',A=bn,B=sn,Y='dt')+gate('INVx1','dec_x1',A=bn,Y='dx1')
    for i,(a,b) in enumerate([(bn,'dp'),('dt','dnp'),('dx1','dp')]):g+=gate('AND2'+drive,'dec_o'+str(i),A=a,B=b,Y=f'xp[{i}]')
    add(tag,['dp','dnp','dt','dx1'],g)
for tag,drive in [('xnor067','xp67'),('xnor1','x1'),('xnor15','x1p5'),('xnor2','x2')]:
    g=gate('XNOR2x1','dec_np',A=an,B=sn,Y='dnp')+gate('INVx1','dec_p',A='dnp',Y='dp')+gate('XNOR2x1','dec_nt',A=bn,B=sn,Y='dnt')+gate('INVx1','dec_x1',A=bn,Y='dx1')
    for i,(a,b) in enumerate([('dx1','dnp'),('dnt','dp'),(bn,'dnp')]):g+=gate('NOR2'+drive,'dec_o'+str(i),A=a,B=b,Y=f'xp[{i}]')
    add(tag,['dp','dnp','dnt','dx1'],g)
for tag,cell in [('xorweak','XOR2xp5'),('xorstrong','XOR2x2')]:
    variants[tag]=variants['xor1'].replace('XOR2x1_ASAP7_75t_R',cell+'_ASAP7_75t_R')
for tag,s in variants.items():
    name='dec_'+tag
    assert s!=src
    s=s.replace('module ao222_explicit(',f'module {name}(',1)
    Path(f'results/{name}-mapped.v').write_text(s)
print(list(variants))
