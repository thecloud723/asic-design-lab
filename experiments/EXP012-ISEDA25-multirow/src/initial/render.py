from pathlib import Path
from klayout import db,lay
import json,sys
P=Path(__file__).parent;D=P/sys.argv[1];m=json.load(open(D/'metrics.json'))
v=lay.LayoutView();v.load_layout(str(D/'fa16_12t.gds'),False);v.load_layer_props(str(P/'validator/pdk/asap7.lyp'));v.max_hier()
W=m['width_nm']/1000;H=m['height_nm']/1000
marks=[]
# Actual markers from report DB via XML coordinates only, no generated circuit drawing
import re,xml.etree.ElementTree as E
for elem in E.parse(D/'drc.lyrdb').findall('.//items/item'):
 cat=elem.findtext('category')
 if 'ACTIVE.LUP' in cat:continue
 vstr=elem.findtext('./values/value') or ''
 pts=re.findall(r'\((-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)',vstr)
 if not pts:continue
 x,y=zip(*[(float(a),float(b))for a,b in pts]);pad=.003
 mk=lay.Marker(v);mk.set_box(db.DBox(min(x)-pad,min(y)-pad,max(x)+pad,max(y)+pad));mk.frame_color=0xffff00;mk.color=0xffff00;mk.line_width=2;mk.dither_pattern=-1;marks.append(mk)
v.save_image_with_options(str(D/'actual_gds.png'),1400,1250,1,1,1,db.DBox(-.025,-.04,W+.025,H+.04),False)
print(D/'actual_gds.png')
