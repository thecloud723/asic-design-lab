module isolated_ao222(input clk,input [7:0] d0,d1,d2,d3,input [1:0] x,input [2:0] xp,output reg [7:0] y);
wire [7:0] pre;
genvar k;
generate for(k=0;k<8;k=k+1) begin:g_ao
AO222x2_ASAP7_75t_R u_ao(.A1(d0[k]),.A2(xp[0]),.B1(d1[k]),.B2(xp[1]),.C1(d2[k]),.C2(xp[2]),.Y(pre[k]));
end endgenerate
always @(posedge clk) y<=pre;
endmodule
