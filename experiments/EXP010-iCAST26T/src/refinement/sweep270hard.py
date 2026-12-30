import gen_yang270hard as g
from concurrent.futures import ProcessPoolExecutor
def run(s):
 return str(g.work(18,s,1,0,0,False,35,14.5))
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=2)as ex:
    for s,r in zip(range(20000,20120),ex.map(run,range(20000,20120))):
       print(s,r,flush=True)
