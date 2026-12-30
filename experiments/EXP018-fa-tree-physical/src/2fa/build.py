import klayout.db as db
from pathlib import Path
import json, math,sys,os
D=Path(__file__).resolve().parent
INPUTS=Path(os.environ.get('EXP018_INPUTS',D/'inputs'))
S=[19,20,30,40,50,60,70,80,90]
V=[18,21,25,35,45,55,65,75,85]
l=db.Layout();l.dbu=.00025
M=lambda n:S[n-1]
v=lambda n:V[n-1]
N=4
def box(a,b,c,d):return db.Box(*[round(x*N) for x in (a,b,c,d)])
def shape(c,layer,x1,y1,x2,y2):c.shapes(l.layer(layer,0)).insert(box(x1,y1,x2,y2))
def label(c,layer,n,x,y):c.shapes(l.layer(layer,251)).insert(db.Text(n,db.Trans(round(x*N),round(y*N))))
def load_layout(p):
 a=db.Layout();a.read(str(p));assert a.dbu==l.dbu;return a
rr=load_layout(INPUTS/'tap_fixed.gds')
lib=load_layout(INPUTS/'75t_selected.gds')
# Flat all physical shapes, routing pins external only, no internal pin label to fake connectivity.
def place(c,src,name,x,y,ns):
 s=src.cell(name)
 for li in src.layer_indices():
  inf=src.get_info(li); out=c.shapes(l.layer(inf.layer,inf.datatype))
  it=s.begin_shapes_rec(li)
  while not it.at_end():
   q=it.shape();tr=db.ICplxTrans(db.Trans(round(x*N),round(y*N)))*it.trans()
   if q.is_text():
    t=q.text.transformed(tr); net=ns.get(t.string)
    if net is not None and inf.datatype in (251,2) and inf.layer in S:
     # Prefix geometry includes arbitrary body text, keep only metal pin labels.
     t.string=net;out.insert(t)
   elif q.is_box():out.insert(q.box.transformed(tr))
   elif q.is_polygon():out.insert(q.polygon.transformed(tr))
   elif q.is_path():out.insert(q.path.transformed(tr))
   it.next()
def vert(c,layer,x,y1,y2,width,end=0):shape(c,layer,x-width/2,min(y1,y2)-end,x+width/2,max(y1,y2)+end)
def horiz(c,layer,x1,x2,y,width,end=0):shape(c,layer,min(x1,x2)-end,y-width/2,max(x1,x2)+end,y+width/2)
def via(c,k,x,y): # k lower metal
 if k in (1,2): w,h=18,18
 elif k==3:w,h=18,24
 elif k==4:w,h=24,24
 else:raise ValueError(k)
 shape(c,v(k+1),x-w/2,y-h/2,x+w/2,y+h/2)
def connect_m2(c, x,y, Y):
 via(c,2,x,y); vert(c,M(3),x,y,Y,18,17)
 via(c,3,x,Y)
def connect_m1(c,x,y,Y):
 via(c,1,x,y); horiz(c,M(2),x,x,y,18,15)
 connect_m2(c,x,y,Y)
def stagewire(c, points,Y):
 for typ,x,y in points:
  (connect_m1 if typ==1 else connect_m2)(c,x,y,Y)
 horiz(c,M(4),min(x for k,x,y in points),max(x for k,x,y in points),Y,24,24)
def flatten_cdl(path,cellmap,instances,outname):
 # Use actual CDL devices from original block, flatten explicitly for KLayout compare.
 subs={}
 for p in path:
  lines=p.read_text().splitlines();pins=None
  for line in lines:
   if line.upper().startswith('.SUBCKT'):
    w=line.split();cell=w[1];pins=w[2:];dev=[];subs[cell]=(pins,dev)
   elif line[0:1].upper()=='M':dev.append(line.split())
 text=['.SUBCKT '+outname+' A B C D E S C1 C2 VDD VSS']
 for idx,(name,ns) in enumerate(instances):
  pins,ds=subs[name]
  # Public FA CDL permits interchange of A/B, and native 75t GDS is the swapped realization.
  if name==FA: ns=ns|{"A":ns["B"],"B":ns["A"]}
  for j,vv in enumerate(ds):
   assert len(vv)>=6
   names=[ns.get(x,f'N{idx}_{x}') for x in vv[1:5]]
   text.append('M'+str(idx)+'_'+str(j)+' '+' '.join(names+vv[5:]))
 text.append('.ENDS '+outname)
 (D/(outname+'.cdl')).write_text('\n'.join(text)+'\n')
R16='FA16_TAP_FIXED';FA='FAx1_ASAP7_75t_R';INV='INVx1_ASAP7_75t_R'
pw={'VDD':'VDD','VSS':'VSS'}
def r16():
 c=l.create_cell('R16_TREE')
 x=864
 # Connect phase: S=internal, first CO external C1.
 p1={'A':'A','B':'B','CI':'C','CO':'C1','S':'S1',**pw}
 p2={'A':'S1','B':'D','CI':'E','S':'S','CO':'C2',**pw}
 omit=lambda d:{k:v for k,v in d.items() if v!='S1'}
 place(c,rr,R16,0,0,omit(p1));place(c,rr,R16,x,0,omit(p2))
 # VSS bottom/top and VDD center common continuous rails at actual M1 rail geometry.
 for y in [0,216,432]: horiz(c,19,648,x,y,18)
 # S1 (stage1 S) M3 trunk extends north; stage2 A M3 trunk south.
 x1,y1=108,396;x2,y2=x+378,36
 ytop=520;ybot=-100;xmid=756
 vert(c,30,x1,y1,ytop,18,17);via(c,3,x1,ytop)
 horiz(c,40,x1,xmid,ytop,24,24);via(c,4,xmid,ytop)
 vert(c,50,xmid,ybot,ytop,24,24)
 horiz(c,40,xmid,x2,ybot,24,24);via(c,4,xmid,ybot)
 vert(c,30,x2,ybot,y2,18,17);via(c,3,x2,ybot)
 # Top-level pin only external signals retained; S1 electrically connected by polygons.
 flatten_cdl([INPUTS/'tap_fixed.cdl'],None,[(R16,p1),(R16,p2)],c.name)
 return c,{'instances':[[R16,0,0],[R16,x,0]],'route_nets':{'S1':{'via3':2,'via4':2,'length_nm':(ytop-y1)+(y2-ybot)+abs(xmid-x1)+abs(x2-xmid)+(ytop-ybot)}},'nominal_width_nm':x+648,'nominal_height_nm':432,'physical_bbox_nm':[v/4 for v in [c.bbox().left,c.bbox().bottom,c.bbox().right,c.bbox().top]]}
def i24():
 c=l.create_cell('I24_TREE')
 # Abut TAPs to FA/INV, same-height standard-cell row. Need 2 FA, 3 INV.
 # Place FA0, inv C1, inv D, inv E, FA1 along common power rails, taps separating devices.
 placement=[]; x=0
 def add(name,ns,W):
  nonlocal x
  placement.append([name,x,0])
  place(c,lib,name,x,0,{k:v for k,v in ns.items() if v not in ('SN','CON','DN','EN')})
  pos=x;x+=W
  placement.append(['TAPCELL_ASAP7_75t_R',x,0]);place(c,lib,'TAPCELL_ASAP7_75t_R',x,0,pw);x+=108
  return pos
 p1={'A':'A','B':'B','CI':'C','SN':'SN','CON':'CON',**pw}
 pc={'A':'CON','Y':'C1',**pw};pd={'A':'D','Y':'DN',**pw};pe={'A':'E','Y':'EN',**pw}
 p2={'A':'SN','B':'DN','CI':'EN','SN':'S','CON':'C2',**pw}
 f0=add(FA,p1,756);ic=add(INV,pc,162);id=add(INV,pd,162);ie=add(INV,pe,162);f1=add(FA,p2,756)
 # Connect FA0 SN and CON (M1/M2) to destinations through independent M3-M4 tracks.
 nn=[('SN',[(1,f0+333,216),(2,f1+141,189)],400),
     ('CON',[(2,f0+290,81),(1,ic+47,135)],500),
     ('DN',[(1,id+135,117),(2,f1+189,153)],600),
     ('EN',[(1,ie+135,117),(2,f1+249,117)],700)]
 for n, pts,Y in nn:stagewire(c,pts,Y)
 flatten_cdl([INPUTS/'75t_FA.cdl',INPUTS/'75t_INV.cdl'],None,[(FA,p1),(INV,pc),(INV,pd),(INV,pe),(FA,p2)],c.name)
 return c,{'instances':placement,'route_nets':{n:{'points':pts,'m4_y':Y,'length_nm':sum(abs(Y-y) for k,x,y in pts)+abs(pts[0][1]-pts[1][1]),'via3':2,'via2':2,'via1':sum(k==1 for k,_,_ in pts)} for n,pts,Y in nn},'nominal_width_nm':x,'nominal_height_nm':270,'physical_bbox_nm':[v/4 for v in [c.bbox().left,c.bbox().bottom,c.bbox().right,c.bbox().top]]}
for fn in (r16,i24):
 c,m=fn(); props=db.SaveLayoutOptions();props.select_this_cell(c.cell_index());l.write(str(D/(c.name+'.gds')),props)
 (D/(c.name+'_placement.json')).write_text(json.dumps(m,indent=2))
 print(c.name,m)
