MUX4 vs AO222 RTL comparison

Files:
  mux4_original.v       Original 4xMUX2 + MUX4 implementation
  ao222_optimized.v     3xMUX2 + 2b-to-onehot/zerohot decode + AO222-equivalent logic
  syn_top.v             Synthesis comparison top; common input ports, both DUTs instantiated
  tbtop.v               Simulation testbench; VCD dump and cycle-by-cycle output comparison

Run with Icarus Verilog:
  iverilog -g2012 -s tbtop -o simv mux4_original.v ao222_optimized.v syn_top.v tbtop.v
  vvp simv

Expected result:
  PASS: original and optimized outputs matched for all tests.
  VCD file: mux_compare.vcd

Notes:
  - Both DUTs register all common inputs on the first rising edge and register the selected output on the next rising edge.
  - sel selects the positive/negative coefficient bank; x selects within that bank.
  - Arithmetic test values are signed 8-bit and intentionally truncate/wrap at 8 bits.
  - The AO222 expression is RTL Boolean logic; actual standard-cell mapping must be checked after synthesis.
