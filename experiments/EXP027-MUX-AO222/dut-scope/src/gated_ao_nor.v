module gated_ao_nor(input wire clk,sel,coef_vld, input wire [1:0] x,
 input wire signed [7:0] c,c2,c3,nc,nc2,nc3, output reg signed [7:0] y);
 reg [1:0] x_r,x_rr;
 wire signed [7:0] dut_y;
 always @(posedge clk) begin
  x_r<=x; x_rr<=x_r; y<=dut_y;
 end
 gated_ao_nor_dut u_dut(.clk(clk),.sel(sel),.coef_vld(coef_vld),.x_rr(x_rr),
  .c(c),.c2(c2),.c3(c3),.nc(nc),.nc2(nc2),.nc3(nc3),.product_out(dut_y));
endmodule

module gated_ao_nor_dut(input wire clk,sel,coef_vld, input wire [1:0] x_rr,
 input wire signed [7:0] c,c2,c3,nc,nc2,nc3, output wire signed [7:0] product_out);
 reg signed [7:0] c_r,c2_r,c3_r,nc_r,nc2_r,nc3_r;
 reg sel_r;
 reg coef_vld_r;
 wire cclk1,cclk2;
 ICGx4_ASAP7_75t_R icg_coef1(.CLK(clk),.ENA(coef_vld),.SE(1'b0),.GCLK(cclk1));
 ICGx4_ASAP7_75t_R icg_coef2(.CLK(clk),.ENA(coef_vld_r),.SE(1'b0),.GCLK(cclk2));
 always @(posedge clk) begin
  coef_vld_r<=coef_vld;
 end
 always @(posedge cclk1) begin
  c_r<=c; c2_r<=c2; c3_r<=c3; nc_r<=nc; nc2_r<=nc2; nc3_r<=nc3;
  sel_r<=sel;
 end
 reg signed [7:0] d0_r,d1_r,d2_r;
 reg sel_rr;
 always @(posedge cclk2) begin
  d0_r<=sel_r?nc3_r:c_r; d1_r<=sel_r?nc2_r:c2_r; d2_r<=sel_r?nc_r:c3_r;
  sel_rr<=sel_r;
 end
 wire [2:0] xp;
 wire sn=~sel_rr, an=~x_rr[0], bn=~x_rr[1];
 wire n107,n108,n109;
 OA21x2_ASAP7_75t_R dec190(.A1(an),.A2(sn),.B(bn),.Y(n107));
 OAI21xp33_ASAP7_75t_R dec191(.A1(an),.A2(sn),.B(bn),.Y(n108));
 AOI21xp33_ASAP7_75t_R dec192(.A1(an),.A2(sn),.B(n108),.Y(xp[0]));
 AOI21xp33_ASAP7_75t_R dec193(.A1(an),.A2(sn),.B(bn),.Y(n109));
 NOR2x1_ASAP7_75t_R dec194(.A(n107),.B(n109),.Y(xp[1]));
 OA21x2_ASAP7_75t_R dec195(.A1(an),.A2(sn),.B(n109),.Y(xp[2]));
 wire signed [7:0] ao_out;
 genvar k;
 generate for(k=0;k<8;k=k+1) begin:g_ao
  AO222x2_ASAP7_75t_R u_ao(.A1(d0_r[k]),.A2(xp[0]),.B1(d1_r[k]),.B2(xp[1]),.C1(d2_r[k]),.C2(xp[2]),.Y(ao_out[k]));
 end endgenerate
 assign product_out=ao_out;
endmodule
