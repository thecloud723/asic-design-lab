from pathlib import Path
import re
s=Path('results/ao222_explicit-mapped.v').read_text()
pat=r'(?ms)^  \w+ _(?:19[0-5]|253|254)_ \(.*?^  \);\n'
assert len(re.findall(pat,s))==8
s=re.sub(pat,'',s).replace('module ao222_explicit(','module dec_preff(',1)
s=s.replace('  wire [2:0] xp;','  wire [2:0] xp;\n  wire p, np, t, nx1, dp0, dp1, dp2;')
g='''
  XOR2x1_ASAP7_75t_R dec_p (.A(x[0]),.B(sel),.Y(p));
  INVx1_ASAP7_75t_R dec_np (.A(p),.Y(np));
  XOR2x1_ASAP7_75t_R dec_t (.A(x[1]),.B(sel),.Y(t));
  INVx1_ASAP7_75t_R dec_nx1 (.A(x[1]),.Y(nx1));
  NAND2x1_ASAP7_75t_R dec_nm0 (.A(nx1),.B(p),.Y(dp0));
  NAND2x1_ASAP7_75t_R dec_nm1 (.A(t),.B(np),.Y(dp1));
  NAND2x1_ASAP7_75t_R dec_nm2 (.A(x[1]),.B(p),.Y(dp2));
  DFFHQNx1_ASAP7_75t_R dec_reg0 (.CLK(clk),.D(dp0),.QN(xp[0]));
  DFFHQNx1_ASAP7_75t_R dec_reg1 (.CLK(clk),.D(dp1),.QN(xp[1]));
  DFFHQNx1_ASAP7_75t_R dec_reg2 (.CLK(clk),.D(dp2),.QN(xp[2]));
'''
s=s.replace('endmodule',g+'\nendmodule')
Path('results/dec_preff-mapped.v').write_text(s)
