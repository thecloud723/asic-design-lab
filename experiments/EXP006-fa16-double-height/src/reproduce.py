import json
import gen_fa16_m2cap as g
for w,seed,dirname in [(10,2452,'v10s2452o0f0p40r0m2e14.5'),(12,2386,'v12s2386o0f0p40r0m2e14.5')]:
    g.data=json.load(open(dirname+'/placement.json'))
    r=g.work(w,seed,1,0,0,False,40,14.5)
    assert r is not None,dirname
    print(r)
