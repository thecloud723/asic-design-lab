module isolated_mux4(input clk,input [7:0] d0,d1,d2,d3,input [1:0] x,input [2:0] xp,output reg [7:0] y);
reg [7:0] pre;
always @* case(x)
2'b00: pre=d0;
2'b01: pre=d1;
2'b10: pre=d2;
2'b11: pre=d3;
endcase
always @(posedge clk) y<=pre;
endmodule
