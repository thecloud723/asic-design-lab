from pathlib import Path
import gzip
for kind in ['free','explicit']:
 src=Path('pnr/sim')/(kind+'-sdf-activity.vcd');dst=Path('pnr/sim')/(kind+'-sdf-first32.vcd')
 with src.open() as i,dst.open('w') as o:
  for l in i:
   if l.startswith('#') and int(l[1:])>16000000:break
   o.write(l)
  o.write('#16000000\n')
 with dst.open('rb') as i,gzip.open(str(dst)+'.gz','wb',compresslevel=9) as o:o.write(i.read())
 name='tb_compare.dut.'
 lines=['[*] GTKWave Analyzer save file','[size] 2370 790','[pos] 0 0','[timestart] 0','*-13.0 0 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1']
 def signal(s,typ='@22'):lines.extend([typ,s])
 lines+=['@200','-COMMON EXCITATION']
 signal('tb_compare.clk','@28');signal('tb_compare.sel','@28');signal('tb_compare.x[1:0]');signal('tb_compare.c[7:0]')
 lines+=['@200','-MUX4 ORIGINAL']
 signal(name+'u_original.mux_out[7:0]');signal(name+'u_original._135_.Y','@28');signal(name+'u_original._155_.D','@28');signal('tb_compare.y_original[7:0]')
 lines+=['@200','-AO222 '+('EXPLICIT' if kind=='explicit' else 'FREE MAPPING')]
 if kind=='explicit':
  signal(name+'u_optimized.xp[2:0]');signal(name+'u_optimized.d0[7:0]');signal(name+'u_optimized.d1[7:0]');signal(name+'u_optimized.d2[7:0]')
 signal(name+'u_optimized.ao_out[7:0]')
 if kind=='free':signal(name+'u_optimized._206_.Y','@28')
 signal(name+'u_optimized.'+('_200_' if kind=='explicit' else '_235_')+'.D','@28')
 signal('tb_compare.y_optimized[7:0]')
 Path('pnr/sim/'+kind+'-sdf.gtkw').write_text('\n'.join(lines)+'\n')
 # True GTKWave crop to 5.9–7.1ns: x transitions and registered outputs visible.
 Path('pnr/sim/'+kind+'-sdf-window.tcl').write_text('gtkwave::setZoomRangeTimes 5900000 7100000\ngtkwave::setMarker '+('6469718' if kind=='explicit' else '6488360')+'\n')
