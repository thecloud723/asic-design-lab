import numpy as np,itertools,csv,json
from pathlib import Path
from xml.sax.saxutils import escape
from html import escape
from math import *
P=Path('report');P.mkdir(exist_ok=True)
def svg_init(w,h,title,sub):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/>',f'<g font-family="Arial, sans-serif" fill="#162a43"><text x="28" y="36" font-size="24" font-weight="bold">{title}</text><text x="28" y="60" font-size="14">{sub}</text>']
def text(s,x,y,v,size=12,c='#334155',bold=False): s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}"'+(' font-weight="bold"' if bold else '')+'>'+escape(str(v))+'</text>')
def line(s,x1,y1,x2,y2,c='#cbd5e1',dash=''):s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="1"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def plot(s,x,y,w,h,t,v,color,xlim,ylim):
 xx=x+(t-xlim[0])/(xlim[1]-xlim[0])*w; yy=y+h-(v-ylim[0])/(ylim[1]-ylim[0])*h
 coords=' '.join(f'{a:.1f},{b:.1f}' for a,b in zip(xx,yy));s.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')
def legend(s,x,y,label,color):
 line(s,x,y-4,x+17,y-4,color);text(s,x+22,y,label,12)
pairs=[(a,b) for a,b in itertools.product(itertools.product([0,1],repeat=3),repeat=2) if a!=b]
target=[((0,0,0),(0,1,1)),((0,0,1),(0,1,0)),((1,1,1),(0,1,0))]
data=np.loadtxt('sim/low9-tt-1fF-buffered.dat',skiprows=1);fix=np.loadtxt('sim/ci_delay_10.dat',skiprows=1)
colors=['#2465ae','#e28726','#16956b','#8b5db7','#2563eb','#cc2936','#099268']
s=svg_init(1120,665,'Ramesh 16T V3 | extracted-RC glitch localization','TT, 0.7 V, 1 fF / output, 6T input drivers, 20 ps nominal input slew')
sample=[]
for col,(a,b) in enumerate(target):
 k=pairs.index((a,b)); st=(2*k+1)*300
 xr=(0,110); t=np.arange(0,110.1,.5)
 x=48+col*365; w=307
 text(s,x,100,''.join(map(str,a))+' → '+''.join(map(str,b))+' (A,B,CI)',17,bold=True)
 segments=[(11,12,13),(15,14),(4,5),(4,)]
 labs=[('A','B','CI'),('XOR','XNOR'),('S','CO'),('S, CI +10ps')]
 labels=['Input pins','Internal complementary signals','Original outputs','CI shifted +10 ps (diagnostic)']
 for r,inds in enumerate(segments):
  y=126+r*126;h=82;ylim=(-.04,.74)
  text(s,x,y-8,labels[r],12,bold=True)
  for val in [0,.35,.7]:
   ly=y+h-(val-ylim[0])/(ylim[1]-ylim[0])*h;line(s,x,ly,x+w,ly,'#b9c4d0' if val!=.35 else '#8c9aab','4 4' if val==.35 else '')
   if col==0:text(s,x-32,ly+4,f'{val:.2f}',10)
  for j,idx in enumerate(inds):
   arr=fix if r==3 else data; vals=np.interp(t+st,arr[:,0]*1e12,arr[:,idx])
   color=([colors[0],colors[1],colors[2]] if r==0 else [colors[3],colors[4]] if r==1 else [colors[5],colors[6]])[j]
   plot(s,x,y,w,h,t,vals,color,xr,ylim);legend(s,x+6+j*95,y+h+15,labs[r][j],color)
   for tt,v in zip(t,vals): sample.append((f'{a}->{b}',r,labs[r][j],tt,v))
  if r==3:
   for tt in [0,25,50,75,100]: text(s,x+tt/110*w-6,y+h+32,tt,11)
text(s,28,653,'Time  (ps, relative to original source transition). Dashed: 0.35 V logic threshold.',12)
s.append('</g></svg>');(P/'waveforms.svg').write_text(''.join(s))
with open(P/'waveforms.csv','w') as f:
 cw=csv.writer(f);cw.writerow(['transition_ABC','time_ps','A_V','B_V','CI_V','XOR_V','XNOR_V','S_V','CO_V','S_CIplus10ps_V','CO_CIplus10ps_V'])
 for a,b in target:
  st=(2*pairs.index((a,b))+1)*300
  for tt in np.arange(0,110.1,.5):
   vals=[np.interp(tt+st,data[:,0]*1e12,data[:,j]) for j in [11,12,13,15,14,4,5]]+[np.interp(tt+st,fix[:,0]*1e12,fix[:,j]) for j in [4,5]]
   cw.writerow([''.join(map(str,a))+'->'+''.join(map(str,b)),tt]+[f'{v:.7g}' for v in vals])
s=svg_init(1100,430,'Input skew sweep | pulse width above 0.5 VDD','Positive skew = CI later than changed A/B. Each case uses a settled initial vector.')
rows=list(csv.DictReader(open('sweep.csv')))
for col,(a,b) in enumerate(target):
 tr=''.join(map(str,a))+'->'+''.join(map(str,b));x=55+col*350;y=115;w=290;h=220
 text(s,x,y-20,tr,17,bold=True)
 for v in [0,25,50,75,100]:
  ly=y+h-v/100*h;line(s,x,ly,x+w,ly);text(s,x-28,ly+4,v,10)
 for v in [-60,-30,0,30,60]:
  xx=x+(v+60)/120*w;text(s,xx-10,y+h+17,v,10)
 for mode,c in [('pex','#cc2936'),('schematic','#d9952c'),('ideal','#2465ae')]:
  rs=[r for r in rows if r['mode']==mode and r['transition']==tr];t=np.array([float(r['source_skew_ps']) for r in rs]);v=np.array([float(r['pulse_width_ps']) for r in rs]);plot(s,x,y,w,h,t,v,c,(-60,60),(0,100))
  for tt,vv in zip(t,v): s.append(f'<circle cx="{x+(tt+60)/120*w:.1f}" cy="{y+h-vv/100*h:.1f}" r="3" fill="{c}"/>')
legend(s,60,390,'Post-layout RC + drivers','#cc2936');legend(s,350,390,'Schematic + same drivers','#d9952c');legend(s,625,390,'Post-layout RC + ideal pin sources','#2465ae')
text(s,28,415,'X: source CI skew (ps)   |   Y: excursion pulse width (ps); zero means no half-VDD crossing.',12)
s.append('</g></svg>');(P/'skew.svg').write_text(''.join(s))
