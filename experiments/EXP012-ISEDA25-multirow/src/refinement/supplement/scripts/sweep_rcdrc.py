import gen_rcdrc as g,json,pathlib,time,random,sys
p=pathlib.Path('.')
a=json.load(open('v9s1000390o0f0p100r0m2e14.5/placement.json'))
b=json.load(open('v10s1301917o0f0p80r0m2e14.5_mrsoft/placement.json'))
cs=json.load(open('candidates_ub8.json'))
# preserve actual two archived finalists, then alternate low-HPWL row placements.
allplacements=[(9,0,a),(10,0,b)]
rng=random.Random(21302)
inds=list(range(18));rng.shuffle(inds)
for i in inds:
 for w in (9,10):allplacements.append((w,1+i,cs[i]))
if len(sys.argv)>1:allplacements=allplacements[:int(sys.argv[1])]
t=time.time()
for w,idx,d in allplacements:
 g.data=d
 for k in range(24 if idx==0 else 4):
  g.HARDVIA=k%4 in (0,1); g.HARD=(k%6==0); g.M3P=[15,60,120][k%3];g.M4P=[20,80,120][k%3];g.VH=[1.,1.4,2.,1.8][k%4]
  try:r=g.work(w,2200000+w*100000+idx*100+k,1,0,0,False,120,14.5)
  except AssertionError:continue
  if r:
   (r/'placement.json').write_text(json.dumps(d,indent=2))
   j=json.load(open(r/'metrics.json'));j['m3_penalty']=g.M3P;j['m4_penalty']=g.M4P;j['via_penalty_scale']=g.VH;j['hard_via']=g.HARDVIA;j['placement_index']=idx
   (r/'metrics.json').write_text(json.dumps(j,indent=2))
   print(r.name,j['via_conf'],j['m3_conf'],j['routing_nodes'],sum(j['vias'].values()),round(time.time()-t,1),flush=True)
