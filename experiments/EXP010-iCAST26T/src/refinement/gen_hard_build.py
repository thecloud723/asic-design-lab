from pathlib import Path
s=Path('gen_yang270.py').read_text()
s=s.replace("h=1 if z<4 else 2; v=1 if z<4 else 2","h=(3 if z==2 else 1 if z<4 else 2); v=(4 if z==2 else 1 if z<4 else 2)")
s=s.replace("h=0 if z<5 else 1;v=1 if z==1 else 2", "h=(1 if z==1 else 0 if z<5 else 1);v=1 if z==1 else 2")
s=s.replace("gap=23 if vz==0 else 0\n       w+=penalty*sum(q!=pos and math.hypot(max(0,abs(q[0]-pos[0])*27-vw),max(0,abs(q[1]-pos[1])*18-vh))<(18 if vz==0 and (q[0]==pos[0] or q[1]==pos[1]) else gap) for q in usedvia[vz])","gap=30 if vz in (0,1) else 33 if vz==2 else 40\n       if any(q!=pos and math.hypot(max(0,abs(q[0]-pos[0])*27-vw),max(0,abs(q[1]-pos[1])*18-vh))<(18 if vz in (0,1) and (q[0]==pos[0] or q[1]==pos[1]) else gap) for q in usedvia[vz]):continue")
s=s.replace("_yang270'","_yang270hard'")
Path('gen_yang270hard.py').write_text(s)
