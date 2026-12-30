set here [file dirname [file normalize [info script]]]
set root [file normalize "$here/../.."]
set plat "$root/platforms/asap7"
set results "$here/results"
set_thread_count 2
read_lef "$plat/lef/asap7_tech_1x_201209.lef"
read_lef "$plat/lef/asap7sc7p5t_28_R_1x_220121a.lef"
foreach lib [lsort [glob "$plat/lib/NLDM/*RVT_TT*.lib"]] {read_liberty $lib}
read_verilog "$results/mul8.v"
link_design mul8
report_units
read_sdc "$here/constraints.sdc"
initialize_floorplan -die_area {0 0 12 12} -core_area {0.75 0.81 11.25 11.19} -site asap7sc7p5t
source "$plat/openRoad/make_tracks.tcl"
source "$plat/setRC.tcl"
source "$plat/openRoad/pdn/global_connect.tcl"
global_connect
place_pins -hor_layers M4 -ver_layers M5
global_placement -density 0.40
detailed_placement
check_placement -verbose
estimate_parasitics -placement
report_design_area
report_worst_slack -max
report_tns
write_def "$results/placed.def"
write_db "$results/placed.odb"
# Build an actual power grid with the ORFS public ASAP7 recipe.
source "$plat/openRoad/pdn/grid_strategy-M1-M2-M5-M6.tcl"
pdngen
set_routing_layers -signal M2-M7
set_global_routing_layer_adjustment M2-M7 0.25
global_route -guide_file "$results/route.guide" -congestion_iterations 30
estimate_parasitics -global_routing
report_worst_slack -max
write_def "$results/global_route.def"
detailed_route -output_drc "$results/drc.rpt" -output_maze "$results/maze.log" -droute_end_iter 30
write_def "$results/routed.def"
write_db "$results/routed.odb"
report_design_area
report_wire_length -detailed_route -summary
report_worst_slack -max
report_tns
# Extract routed RC and update STA. Preserve the actual routed DEF even if RC extraction cannot complete.
if {[catch {extract_parasitics -ext_model_file "$plat/rcx_patterns.rules"; write_spef "$results/routed.spef"; read_spef "$results/routed.spef"} err]} {
  puts "RC_EXTRACTION_FAILED: $err"
} else {
  puts "POST_ROUTE_EXTRACTED_STA"
  report_worst_slack -max
  report_tns
  report_checks -path_delay max -format full_clock_expanded
}
exit
