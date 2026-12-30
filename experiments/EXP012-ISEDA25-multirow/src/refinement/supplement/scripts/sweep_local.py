import gen_rcdrc as g,json,pathlib,time,random,sys,itertools
p=pathlib.Path('.')
x=[
('v9s1000390o0f0p100r0m2e14.5',[
(['S'],[('S',0,8,20),('S',0,12,20),('S',0,12,14)]),
(['BB'],[('BB',0,6,8)]),
(['A','BB'],[('BB',0,6,8)]),
(['S','BB'],[('S',0,8,20),('S',0,12,20),('S',0,12,14),('BB',0,6,8)]),
(['H'],[('H',0,11,18),('H',0,11,16)]),
(['H','S'],[('S',0,8,20),('S',0,12,20)]),
(['A','H','HB'],[]),
]),('v10s1301917o0f0p80r0m2e14.5_mrsoft',[
(['A'],[('A',0,3,20),('A',0,6,20)]),
(['B'],[('B',0,10,10),('B',1,2,12)]),
(['B'],[('B',0,10,10),('B',1,3,12)]),
(['A','B'],[('A',0,3,20),('A',0,6,20),('B',0,10,10),('B',1,2,12)]),
(['H','BB'],[]),
(['H','CI'],[]),
(['HB'],[('HB',0,9,8)]),
(['H','BB','CI'],[]),
])]
t=time.time()
for base,plans in x:
 g.data=json.load(open(p/base/'placement.json'));g.incumbent=json.load(open(p/base/'route.json'))
 w=json.load(open(p/base/'metrics.json'))['sites']
 for i,(rip,forbid) in enumerate(plans):
  g.RIP=set(rip);g.FORBID=set(forbid)
  for k in range(6):
   g.HARDVIA=k%3==0;g.HARD=False;g.M3P=[0,8,40][k%3];g.M4P=[0,10,30][k%3];g.VH=[1.,1.,1.3][k%3];g.MAXZ=4
   try:r=g.work(w,4300000+w*10000+i*100+k,1,0,0,False,80+40*(k//3),14.5)
   except AssertionError:continue
   if r:
    (r/'placement.json').write_text(json.dumps(g.data,indent=2))
    j=json.load(open(r/'metrics.json'));j['m3_penalty']=g.M3P;j['m4_penalty']=g.M4P;j['via_penalty_scale']=g.VH;j['hard_via']=g.HARDVIA;j['baseline']=base;j['forbid']=forbid
    (r/'metrics.json').write_text(json.dumps(j,indent=2))
    print(r.name,j['via_conf'],j['m3_conf'],j['routing_nodes'],sum(j['vias'].values()),round(time.time()-t,1),flush=True)
