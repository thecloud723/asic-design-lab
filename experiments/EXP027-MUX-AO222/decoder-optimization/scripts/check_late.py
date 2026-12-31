exec(open('decoder-optimization/scripts/analyze_corner.py').read().split('rows=[]')[0])
for top in ['ao222_explicit','dec_preff','dec_xor1','dec_xorstrong']:
 d=Path('corners/SS/run/pnr/sim')/(top+'-sdf')
 e=vcd(d/'activity.vcd')
 print(top,'200ps',count(e,200000),'249ps',count(e,249000),'499ps',count(e,499000),flush=True)
