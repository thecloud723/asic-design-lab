import gen_fa16_m2cap as g,random,json,sys
g.data=json.load(open('v10s2452o0f0p40r0m2e14.5/placement.json'))
w=int(sys.argv[1]);n=int(sys.argv[2]);t=int(sys.argv[3])
for i in range(n):
 r=g.work(w,900000+w*10000+t*1000+i,1,0,0,False,[40,80,120,200][i%4],14.5)
 if r:
  m=json.load(open(r/'metrics.json'));print(r.name,m['via2_conflicts'],m['routing_nodes'],flush=True)
