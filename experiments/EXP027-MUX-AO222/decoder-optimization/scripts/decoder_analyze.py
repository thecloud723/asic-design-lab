from pathlib import Path
import csv,re,collections,json
P=Path('pnr')
base='tb_compare.dut.u_optimized.'
wanted={base+'xp',base+'ao_out','tb_compare.y_optimized','tb_compare.x','tb_compare.sel'}
def read(path):
    scopes=[];ids={};events=collections.defaultdict(list);last={};tog=collections.Counter();t=0
    with path.open() as f:
        for line in f:
            w=line.split()
            if w[0]=='$scope':scopes.append(w[2])
            elif w[0]=='$upscope':scopes.pop()
            elif w[0]=='$var':
                name='.'.join(scopes+[w[4]])
                if name in wanted:ids.setdefault(w[3],[]).append(name)
            elif w[0]=='$enddefinitions':break
        assert set(sum(ids.values(),[]))==wanted,ids
        for line in f:
            l=line.strip()
            if not l:continue
            if l[0]=='#':t=int(l[1:]);continue
            if l[0]=='b': v,k=l[1:].split()
            elif l[0] in '01xz':v,k=l[0],l[1:]
            else:continue
            if k not in ids:continue
            v=None if 'x' in v or 'z' in v else int(v,2)
            for n in ids[k]:
                old=last.get(n)
                if v==old:continue
                if old is not None and v is not None:tog[n]+=(v^old).bit_count()
                last[n]=v
                events[n].append((t,v))
    return tog,events
def powrow(log,k):
    txt=log.read_text()
    return [float(x)*1e6 for x in re.search(r'^'+k+r'\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)',txt,re.M).groups()]
def area(top):
    # Exact sum from routed instance types + Liberty area. 
    s=(P/top/'routed.v').read_text()
    cells=collections.Counter(re.findall(r'(?m)^\s*(\w+_ASAP7_75t_R)\s+\S+\s*\(',s))
    return sum(areas[k]*n for k,n in cells.items()),sum(cells.values())
areas={}
for f in Path('env/platforms/asap7/lib/NLDM').glob('*.lib'):
  s=f.read_text()
  for m in re.finditer(r'cell\s*\(([^)]+)\)\s*\{(.*?)(?=\n\s*cell\s*\(|\Z)',s,re.S):
    a=re.search(r'\barea\s*:\s*([\d.]+)',m[2]);areas[m[1]]=float(a[1])
rows=[];examples={}
for top in ['ao222_explicit','dec_n067','dec_n1','dec_n15','dec_n2','dec_sym1','dec_sym2','dec_xorweak','dec_xor1','dec_xorstrong','dec_xor2','dec_xnor067','dec_xnor1','dec_xnor15','dec_xnor2','dec_preff']:
    for mode in ['zero','sdf']:
        d=P/'sim'/f'{top}-{mode}'
        if not (d/'power.log').exists():continue
        if 'PASS checked=16384' not in (d/'activity.log').read_text() or 'PASS checked=2048' not in (d/'exhaustive.log').read_text():continue
        tog,ev=read(d/'activity.vcd')
        xp=ev[base+'xp']; ao=ev[base+'ao_out']
        # Quantify exact previous/next target cycle from original example at time 6.25 ns.
        close=lambda e:[(round(t/1000,3),v) for t,v in e if 6250000<=t<6750000]
        # consecutive valid nonzero states separated by zero/multi-hot (after settling each flip), count width from events
        gaps=[];over=[]
        for i in range(1,len(xp)-1):
            t,v=xp[i];p=xp[i-1][1];end,n=xp[i+1];width=(end-t)/1000
            if p in (1,2,4) and n in (1,2,4) and p!=n and width<=200:
                if v==0:gaps.append(width)
                elif v is not None and v.bit_count()>1:over.append(width)
        # Target bit4 glitch width; based on actual pre-FF bit transition
        bit=[];prev=None
        for t,v in ao:
            if v is None:continue
            b=(v>>4)&1
            if b!=prev and 6250000<=t<6750000:bit.append((t/1000,b))
            prev=b
        pulse=bit[1][0]-bit[0][0] if len(bit)==2 and bit[0][1]==0 and bit[1][1]==1 else 0.0
        ar,cnt=area(top)
        timing=(P/f'{top}.log').read_text()
        wns=float(re.findall(r'worst slack max\s+([\d.-]+)',timing)[-1]);hold=float(re.findall(r'worst slack min\s+([\d.-]+)',timing)[-1])
        r=dict(top=top,mode=mode,area=ar,cells=cnt,wns=wns,hold=hold,drc=(P/top/'drc.rpt').stat().st_size,pre_tog=tog[base+'ao_out'],out_tog=tog['tb_compare.y_optimized'],xp_tog=tog[base+'xp'],gap_count=len(gaps),gap_max_ps=max(gaps,default=0),overlap_count=len(over),overlap_max_ps=max(over,default=0),target_bit4_low_ps=round(pulse,3),comb_uW=powrow(d/'power.log','Combinational')[3],seq_uW=powrow(d/'power.log','Sequential')[3],clk_uW=powrow(d/'power.log','Clock')[3],total_uW=powrow(d/'power.log','Total')[3])
        rows.append(r);examples[f'{top}-{mode}']={'xp':close(xp),'ao':close(ao),'bit4':bit}
        print(r,flush=True)
if rows:
 with open('decoder_summary.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 Path('decoder_examples.json').write_text(json.dumps(examples,indent=2))
