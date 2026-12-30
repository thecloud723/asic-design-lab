# Virtual clock, 2000 ps; no physical clock tree in a purely combinational multiplier.
create_clock -name virtual_clk -period 2000
set_input_delay -clock virtual_clk 0 [all_inputs]
set_output_delay -clock virtual_clk 0 [all_outputs]
set_input_transition 20 [all_inputs]
set_load 3.898 [all_outputs]
