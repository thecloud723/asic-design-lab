import sys,pathlib, shutil,json
from klayout import db
src=pathlib.Path('v10s810006o0f0p40r0m2e14.5_shift');dst=pathlib.Path(sys.argv[1]);dst.mkdir(exist_ok=True)
l=db.Layout();l.read(str(src/'fa16_12t.gds'));c=l.top_cell()
def ib(b): return db.Box(*[round(x*4) for x in b])
def rm(ly,b):
 sh=[s for s in c.shapes(l.layer(ly,0)).each() if s.bbox()==ib(b)]
 assert len(sh)==1,(ly,b,len(sh));sh[0].delete()
def add(ly,b):c.shapes(l.layer(ly,0)).insert(ib(b))
def via(ly,x,y,w,h):add(ly,(x-w/2,y-h/2,x+w/2,y+h/2))
# H: replace lower-to-middle M3 trunk at x324 with M5 to separate H V3s and free lower A region
rm(35,(315,60,333,84));rm(35,(315,204,333,228));rm(30,(315,55,333,233))
rm(25,(315,171,333,189));rm(20,(309.5,171,338.5,189));add(20,(301,171,338.5,189));via(25,315,180,18,18);add(30,(306,171,324,233)) # H same-net edge touch to x297
for y in [72,216]:via(45,270,y,24,24)
add(50,(258,48,282,240))
# A: remove intermediate via x297y72; make x302 M3 route to lower M4 y0 then existing A branch x216.
rm(25,(288,63,306,81));rm(25,(288,99,306,117));rm(30,(288,55,306,125))
via(25,302,108,18,18);rm(20,(282.5,99,311.5,117));add(20,(282.5,99,316,117));add(30,(293,-17,311,117))
rm(30,(207,19,225,89));add(30,(207,-17,225,89))
for x in [216,302]:via(35,x,0,18,24)
add(40,(192,-12,326,12))
# B: trim M3 only where V3 y144 covers low edge.
rm(30,(261,127,279,269));add(30,(256,127,274,269));rm(35,(261,132,279,156));via(35,265,144,18,24)
for y in [180,252]:
 rm(25,(261,y-9,279,y+9));via(25,265,y,18,18);rm(20,(255.5,y-9,284.5,y+9));add(20,(251,y-9,284.5,y+9))
# A right V2 corner: shift V2 to x405 y72 and jog M3; shift coincident BB V2/M3 to x447.
rm(25,(369,63,387,81));rm(20,(201.5,63,392.5,81));add(20,(201.5,63,416.5,81))
via(25,402,72,18,18);add(30,(369,55,411,89))
rm(25,(423,27,441,45));rm(25,(423,135,441,153));rm(30,(423,19,441,161))
rm(20,(309.5,27,446.5,45));add(20,(309.5,27,452,45))
rm(20,(201.5,135,446.5,153));add(20,(201.5,135,452,153))
for y in [36,144]:via(25,438,y,18,18)
add(30,(429,19,447,161))
# Write
l.write(str(dst/'fa16_12t.gds'));shutil.copy(src/'fa16_12t.cdl',dst/'fa16_12t.cdl')
