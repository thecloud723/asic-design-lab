set root [file dirname [file normalize [info script]]]
set top $::env(TOP)
set plat "$root/env/platforms/asap7"
set out "$root/pnr/$top"
foreach lib [lsort [glob "$plat/lib/NLDM/*.lib"]] {read_liberty $lib}
read_db "$out/routed.odb"
create_clock -name clk -period 500 [get_ports clk]
set data_inputs {}
foreach p [all_inputs] {if {[get_full_name $p] ne "clk"} {lappend data_inputs $p}}
set_input_delay -clock clk -clock_fall 0 $data_inputs
set_output_delay -clock clk 0 [get_ports y*]
set_input_transition 20 $data_inputs
set_load 3.898 [get_ports y*]
set_propagated_clock [all_clocks]
read_spef "$out/routed.spef"
report_check_types -clock_gating_setup -clock_gating_hold -min_pulse_width -max_capacitance -max_slew -digits 4
report_checks -path_delay min_max -to [get_pins */ENA] -group_path_count 10 -format end -digits 4
exit
