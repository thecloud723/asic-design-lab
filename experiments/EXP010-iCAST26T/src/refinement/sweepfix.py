import gen_yang324 as g
import gen_yang270 as h
from concurrent.futures import ProcessPoolExecutor
def run(t):
    mode,seed=t
    j=g if mode==324 else h
    return str(j.work(18,seed,1,0,0,False,35,14.5))
if __name__=='__main__':
    tasks=[(324,s)for s in range(19006,19066)] + [(270,s)for s in range(19013,19043)]
    with ProcessPoolExecutor(max_workers=2)as ex:
        for t,r in zip(tasks,ex.map(run,tasks)):
            print(t,r,flush=True)
