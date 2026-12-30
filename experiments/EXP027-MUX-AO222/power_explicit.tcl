set root [file dirname [file normalize [info script]]]
set top $::env(TOP)
foreach lef [lsort [glob "$root/env/platforms/asap7/lef/*.lef"]] {read_lef $lef}
foreach lib [lsort [glob "$root/env/platforms/asap7/lib/NLDM/*.lib"]] {read_liberty $lib}
read_verilog "$root/results/$top-mapped.v"
link_design $top
create_clock -name clk -period 500 [get_ports clk]
set data_inputs {}
foreach p [all_inputs] {if {[get_full_name $p] ne "clk"} {lappend data_inputs $p}}
set_input_delay -clock clk 0 $data_inputs
set_output_delay -clock clk 0 [get_ports y*]
set_input_transition 20 $data_inputs
set_load 3.898 [get_ports y*]
read_vcd -scope $::env(SCOPE) "$root/results/explicit-activity.vcd"
report_activity_annotation
report_power -digits 6
exit
