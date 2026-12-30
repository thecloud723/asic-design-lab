import gen_target as g,json,sys
# Net selections based on localized V2 and V3 interactions; only route affected nets.
plans=[
({'A'}, {('A',0,11,4)}),
({'XOR'}, {('XOR',1,11,12)}),
({'XOR'}, {('XOR',1,12,12)}),
({'A','XOR'}, {('A',0,11,4),('XOR',1,11,12)}),
({'A','XOR'}, {('A',0,11,4),('XOR',1,12,12)}),
({'A','B','XNOR'}, {('A',0,11,4)}),
({'A','XOR','CI'}, {('A',0,11,4),('XOR',1,11,12)}),
({'A','XOR','CI'}, {('A',0,11,4),('XOR',1,12,12)}),
]
for pi,(nets,forbid) in enumerate(plans):
 g.RIP=nets;g.FORBID=forbid
 for k in range(6):
  g.HARD=False;g.HARDVIA=k in (0,1);g.M3P=[10,30,60][k%3]
  r=g.work(10,1302000+pi*100+k,1,0,0,False,80,14.5)
  if r:
   m=json.load(open(r/'metrics.json'));print(r.name,m['via_conf'],m['m3_conf'],m['routing_nodes'],pi,k,flush=True)
