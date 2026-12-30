# Extend real R16 placement using physically validated M3 portals and independent M4/M5 channels.
from pathlib import Path
import sys,json
# load library/functions without executing micro benchmark builder
src=(Path(__file__).parent/'build.py').read_text().split('for fn in (r16,i24):')[0]
exec(src)
c=l.create_cell('R16_TREE8')
ports=[]
for x in range(4):
 ports.extend([f'{n}{x}' for n in 'ABCD'])
outpins=[f'U{x}' for x in range(5)]+[f'V{x}' for x in range(1,5)]
inst=[]
for i in range(4):
 inst.append((R16,{'A':f'A{i}','B':f'B{i}','CI':f'C{i}','CO':f'K{i+1}' if i<3 else 'U4','S':f'M{i}',**pw}))
for i in range(4):
 inst.append((R16,{'A':f'M{i}','B':f'K{i}' if i else 'VSS','CI':f'D{i}','CO':f'V{i+1}','S':f'U{i}',**pw}))
for i,(name,pin) in enumerate(inst):place(c,rr,R16,864*i,0,{k:v for k,v in pin.items() if v in ports+outpins+['VDD','VSS'] and not (i==4 and k=='B')})
for i in range(7):
 for y in [0,216,432]:horiz(c,19,864*i+648,864*(i+1),y,18)
meta=[]
def outerwire(net,a,srcport,b,dstport,index):
 x1=864*a+srcport;y1=396;x2=864*b+dstport;y2=36
 ytop=520+index*80;ybot=-100-index*80;xmid=864*a+756+(index%2)*64
 vert(c,30,x1,y1,ytop,18,17);via(c,3,x1,ytop)
 horiz(c,40,x1,xmid,ytop,24,24);via(c,4,xmid,ytop)
 vert(c,50,xmid,ybot,ytop,24,24)
 horiz(c,40,xmid,x2,ybot,24,24);via(c,4,xmid,ybot)
 vert(c,30,x2,ybot,y2,18,17);via(c,3,x2,ybot)
 meta.append(dict(net=net,length_nm=ytop-y1+y2-ybot+abs(xmid-x1)+abs(x2-xmid)+ytop-ybot))
for i in range(4):
 outerwire(f'M{i}',i,108,i+4,378,2*i)
 if i<3:outerwire(f'K{i+1}',i,324,i+5,270,2*i+1)
# tie K0=B of lane0 to real VSS portal; connect in bottom channel unique between existing tracks.
x1=864*4+270;x2=864*4+486;Y=-750
vert(c,30,x1,36,Y,18,17);via(c,3,x1,Y)
vert(c,30,x2,0,Y,18,17);via(c,3,x2,Y)
horiz(c,40,x1,x2,Y,24,24)
flatten_cdl([INPUTS/'tap_fixed.cdl'],None,inst,c.name)
p=D/(c.name+'.cdl');s=p.read_text().splitlines();s[0]='.SUBCKT '+c.name+' '+' '.join(ports+outpins+['VDD','VSS']);p.write_text('\n'.join(s)+'\n')
props=db.SaveLayoutOptions();props.select_this_cell(c.cell_index());l.write(str(D/(c.name+'.gds')),props);(D/(c.name+'_placement.json')).write_text(json.dumps(meta,indent=2))
