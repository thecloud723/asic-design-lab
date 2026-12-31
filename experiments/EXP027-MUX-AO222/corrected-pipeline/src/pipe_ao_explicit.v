module pipe_ao_explicit(input wire clk,sel, input wire [1:0] x,
 input wire signed [7:0] c,c2,c3,nc,nc2,nc3, output reg signed [7:0] y);
 reg signed [7:0] c_r,c2_r,c3_r,nc_r,nc2_r,nc3_r;
 reg sel_r; reg [1:0] x_r,x_rr;
 always @(posedge clk) begin
  c_r<=c; c2_r<=c2; c3_r<=c3; nc_r<=nc; nc2_r<=nc2; nc3_r<=nc3;
  sel_r<=sel; x_r<=x; x_rr<=x_r;
 end
 reg signed [7:0] d0_r,d1_r,d2_r;
 reg sel_rr;
 always @(posedge clk) begin
  d0_r<=sel_r?nc3_r:c_r; d1_r<=sel_r?nc2_r:c2_r; d2_r<=sel_r?nc_r:c3_r;
  sel_rr<=sel_r;
 end
 wire [2:0] xp;
 assign xp[0]=sel_rr?(x_rr==2'b00):(x_rr==2'b01);
 assign xp[1]=sel_rr?(x_rr==2'b01):(x_rr==2'b10);
 assign xp[2]=sel_rr?(x_rr==2'b10):(x_rr==2'b11);
 wire signed [7:0] ao_out;
 genvar k;
 generate for(k=0;k<8;k=k+1) begin:g_ao
  AO222x2_ASAP7_75t_R u_ao(.A1(d0_r[k]),.A2(xp[0]),.B1(d1_r[k]),.B2(xp[1]),.C1(d2_r[k]),.C2(xp[2]),.Y(ao_out[k]));
 end endgenerate
 always @(posedge clk) y<=ao_out;
endmodule
