from pathlib import Path
import klayout.db as db
D=Path(__file__).parent
for n,probes in {'R16_TREE':[('S1',432,520)],'I24_TREE':[('SN',1000,400),('CON',500,500),('DN',1500,600),('EN',1700,700)]}.items():
 l=db.Layout();l.read(str(D/(n+'.gds')));c=l.top_cell()
 for name,x,y in probes:c.shapes(l.layer(40,251)).insert(db.Text(name,db.Trans(x*4,y*4)))
 c.name=n+'_PROBE';l.write(str(D/(c.name+'.gds')))
 s=(D/(n+'.cdl')).read_text().splitlines();s[0]=s[0].replace(n,c.name)+' '+' '.join(a[0] for a in probes);s[-1]=s[-1].replace(n,c.name)
 (D/(c.name+'.cdl')).write_text('\n'.join(s)+'\n')
