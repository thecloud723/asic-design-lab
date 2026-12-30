from pathlib import Path
import sys,re
a=Path(sys.argv[1]);b=Path(sys.argv[2]);lines=a.read_text().splitlines()
parent={}
def root(x):
 while x in parent:x=parent[x]
 return x
pin=[]
for l in lines:
 if l.upper().startswith('.SUBCKT '):pin=l.split()[2:]
zero=[]
for l in lines:
 t=l.split()
 if t and t[0].upper().startswith('R') and len(t)==4 and float(t[-1])==0:
  u,v=root(t[1]),root(t[2]);zero.append(t)
  if u==v:continue
  if v in pin:
   if u in pin:raise ValueError('Shorts independent ports')
   u,v=v,u
  parent[v]=u
out=[]
for l in lines:
 t=l.split()
 if not t or t[0].startswith('*') or t[0].upper().startswith('.'):out.append(l);continue
 if t in zero:continue
 t=[root(x) for x in t]
 if t[0].upper().startswith('R') and t[1]==t[2]:continue
 out.append(' '.join(t))
b.parent.mkdir(parents=True,exist_ok=True)
b.write_text('* Analytical 0-ohm node equivalence only; original PEX retained.\n'+'\n'.join(out)+'\n')
print('zero resistors',zero,'nodes',parent)
