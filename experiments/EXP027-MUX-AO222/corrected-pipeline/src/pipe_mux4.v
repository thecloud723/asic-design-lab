module pipe_mux4(input wire clk,sel, input wire [1:0] x,
 input wire signed [7:0] c,c2,c3,nc,nc2,nc3, output reg signed [7:0] y);
 reg signed [7:0] c_r,c2_r,c3_r,nc_r,nc2_r,nc3_r;
 reg sel_r; reg [1:0] x_r,x_rr;
 always @(posedge clk) begin
  c_r<=c; c2_r<=c2; c3_r<=c3; nc_r<=nc; nc2_r<=nc2; nc3_r<=nc3;
  sel_r<=sel; x_r<=x; x_rr<=x_r;
 end
 reg signed [7:0] d0_r,d1_r,d2_r,d3_r;
 always @(posedge clk) begin
  d0_r<=sel_r?nc3_r:8'sd0; d1_r<=sel_r?nc2_r:c_r;
  d2_r<=sel_r?nc_r:c2_r; d3_r<=sel_r?8'sd0:c3_r;
 end
 reg signed [7:0] mux_out;
 always @* case(x_rr)
  2'b00:mux_out=d0_r; 2'b01:mux_out=d1_r; 2'b10:mux_out=d2_r; 2'b11:mux_out=d3_r;
  default:mux_out=8'sd0;
 endcase
 always @(posedge clk) y<=mux_out;
endmodule
