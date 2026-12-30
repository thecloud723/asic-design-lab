import pathlib,xml.etree.ElementTree as E,collections,json
a=[]
for p in pathlib.Path('.').glob('v*/drc.lyrdb'):
 try:
  t=E.parse(p); c=collections.Counter(x.text.strip("'") for x in t.findall('.//items/item/category'))
  l=(p.parent/'lvs.log').read_text()
  if 'netlists match' not in l and 'Netlists match' not in l and 'not match' not in l:continue
  lvs='netlists match' in l
  m=json.load(open(p.parent/'metrics.json'));h=json.load(open(p.parent/'placement.json'))
  a.append({'candidate':p.parent.name,'DRC':sum(c.values()),'lvs_match':lvs,'category':dict(c),'sites':m['sites'],'area_um2':m['area_um2'],'hpwl_nm':h['hpwl_nm'],'assignment':h['assignment']})
 except:pass
a=sorted(a,key=lambda d:(not d['lvs_match'],d['DRC'],d['sites']))
pathlib.Path('physical_results.json').write_text(json.dumps(a,indent=2))
print('complete',len(a),'LVS',sum(z['lvs_match'] for z in a))
for w in [9,10]:
 b=[x for x in a if x['sites']==w and x['lvs_match']]
 print('sites',w,'tested',len(b),'best',b[:1])
