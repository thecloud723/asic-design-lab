set root [file dirname [file normalize [info script]]]
set top $::env(TOP)
set plat "$root/env/platforms/asap7"
set out "$root/pnr/$top"
file mkdir $out
set_thread_count 2
foreach lef [lsort [glob "$plat/lef/*.lef"]] {read_lef $lef}
foreach lib [lsort [glob "$plat/lib/NLDM/*.lib"]] {read_liberty $lib}
read_verilog "$root/results/$top-mapped.v"
link_design $top
create_clock -name clk -period 500 [get_ports clk]
set data_inputs {}
foreach p [all_inputs] {if {[get_full_name $p] ne "clk"} {lappend data_inputs $p}}
set_input_delay -clock clk -clock_fall 0 $data_inputs
set_output_delay -clock clk 0 [get_ports y*]
set_input_transition 20 $data_inputs
set_load 3.898 [get_ports y*]
initialize_floorplan -die_area {0 0 10 10} -core_area {0.756 0.810 9.234 9.180} -site asap7sc7p5t
source "$plat/openRoad/make_tracks.tcl"
source "$plat/setRC.tcl"
source "$plat/openRoad/pdn/global_connect.tcl"
global_connect
if {$top eq "isolated_mux4"} {
 place_pins -hor_layers M4 -ver_layers M5
 write_pin_placement "$root/pnr/isolated-pins.tcl" -placed_status
} else {
 source "$root/pnr/isolated-pins.tcl"
}
global_placement -density 0.40
detailed_placement
check_placement -verbose
estimate_parasitics -placement
# CTS uses same buffers and knobs on all designs.
clock_tree_synthesis -root_buf BUFx4_ASAP7_75t_R -buf_list {BUFx2_ASAP7_75t_R BUFx4_ASAP7_75t_R BUFx8_ASAP7_75t_R} -sink_clustering_enable
set_propagated_clock [all_clocks]
detailed_placement
check_placement -verbose
estimate_parasitics -placement
report_clock_skew -setup
report_worst_slack -max
report_worst_slack -min
write_def "$out/placed.def"
source "$plat/openRoad/pdn/grid_strategy-M1-M2-M5-M6.tcl"
pdngen
set_routing_layers -signal M2-M7 -clock M3-M7
set_global_routing_layer_adjustment M2-M7 0.25
global_route -guide_file "$out/route.guide" -congestion_iterations 30
estimate_parasitics -global_routing
detailed_route -output_drc "$out/drc.rpt" -output_maze "$out/maze.log" -droute_end_iter 30
write_def "$out/routed.def"
write_db "$out/routed.odb"
write_verilog -sort "$out/routed.v"
report_design_area
report_wire_length -detailed_route -summary
extract_parasitics -ext_model_file "$plat/rcx_patterns.rules"
write_spef "$out/routed.spef"
read_spef "$out/routed.spef"
report_worst_slack -max
report_worst_slack -min
report_tns
report_checks -path_delay max -format full_clock_expanded -digits 4
report_checks -path_delay min -format full_clock_expanded -digits 4
report_clock_skew -setup
write_sdf -include_typ -digits 4 -no_timestamp "$out/routed.sdf"
exit
