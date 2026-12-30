import pathlib,subprocess,os,concurrent.futures,xml.etree.ElementTree as E,collections,json
R=pathlib.Path(__file__).resolve().parent; V=R/'validator'; env=dict(os.environ); env['LD_LIBRARY_PATH']=str(V/'root/usr/lib/klayout')+':'+str(V/'root/usr/lib/x86_64-linux-gnu');env['QT_QPA_PLATFORM']='offscreen';env['RUBYLIB']=str(V/'root/usr/lib/ruby/3.3.0')+':'+str(V/'root/usr/lib/x86_64-linux-gnu/ruby/3.3.0');env['GEM_HOME']=str(V/'root/usr/lib/ruby/gems/3.3.0')
def run(d):
    with (d/'drc.log').open('w')as f:
        p=subprocess.run([str(V/'root/usr/lib/klayout/klayout'),'-b','-r',str(V/'pdk/drc/asap7.lydrc'),'-rd','input='+str(d/'yang26.gds'),'-rd','topcell=YANG26_PHYS32','-rd','report='+str(d/'drc.lyrdb'),'-rd','threads=1'],env=env,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode or not (d/'drc.lyrdb').exists():return d.name,{'failed':999}
    return d.name,dict(collections.Counter(x.text for x in E.parse(d/'drc.lyrdb').findall('.//items/item/category')))
if __name__=='__main__':
    tasks=sorted(R.glob("v*yang324"))+sorted(R.glob("v*yang270"))
    with concurrent.futures.ThreadPoolExecutor(2)as pool:
      for d,res in pool.map(run,tasks):
        print(d,sum(res.values()),json.dumps(res),flush=True)
