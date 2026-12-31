set root [file dirname [file dirname [file dirname [file normalize [info script]]]]]
set top $::env(TOP)
set corner $::env(CORNER)
set out "$root/corners/$corner/run/pnr/$top"
foreach lib [lsort [glob "$root/corners/$corner/*.lib"]] {read_liberty $lib}
read_db "$root/pnr/$top/routed.odb"
create_clock -name clk -period 500 [get_ports clk]
set data_inputs {}
foreach p [all_inputs] {if {[get_full_name $p] ne "clk"} {lappend data_inputs $p}}
set_input_delay -clock clk -clock_fall 0 $data_inputs
set_output_delay -clock clk 0 [get_ports y*]
set_input_transition 20 $data_inputs
set_load 3.898 [get_ports y*]
set_propagated_clock [all_clocks]
read_spef "$root/pnr/$top/routed.spef"
report_worst_slack -max
report_worst_slack -min
report_tns
write_sdf -include_typ -digits 4 -no_timestamp "$out/routed.sdf"
exit
