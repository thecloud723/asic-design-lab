module ICGx4_ASAP7_75t_R(CLK, ENA, SE, GCLK);
 input CLK, ENA, SE;
 output GCLK;
 reg IQ;
 always @(CLK or ENA or SE) if (!CLK) IQ = ENA | SE;
 assign GCLK = CLK & IQ;
endmodule
