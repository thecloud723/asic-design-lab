from pathlib import Path
P=Path('icg-boundary/src');P.mkdir(parents=True,exist_ok=True)
S=Path('corrected-pipeline/src')
tops=['pipe_mux4','pipe_ao_free','pipe_ao_explicit','pipe_ao_nor','pipe_ao_xor']
for t in tops:
 n=t.replace('pipe_','gated_');s=(S/(t+'.v')).read_text().replace('module '+t,'module '+n).replace('input wire clk,sel,','input wire clk,sel,coef_vld,')
 s=s.replace(' reg sel_r; reg [1:0] x_r,x_rr;',''' reg sel_r; reg [1:0] x_r,x_rr;
 reg coef_vld_r;
 wire cclk1,cclk2;
 ICGx4_ASAP7_75t_R icg_coef1(.CLK(clk),.ENA(coef_vld),.SE(1'b0),.GCLK(cclk1));
 ICGx4_ASAP7_75t_R icg_coef2(.CLK(clk),.ENA(coef_vld_r),.SE(1'b0),.GCLK(cclk2));
 always @(posedge clk) begin
  coef_vld_r<=coef_vld;
  x_r<=x; x_rr<=x_r;
 end''')
 s=s.replace(' always @(posedge clk) begin\n  c_r<=',' always @(posedge cclk1) begin\n  c_r<=').replace('sel_r<=sel; x_r<=x; x_rr<=x_r;','sel_r<=sel;')
 s=s.replace(' always @(posedge clk) begin\n  d0_r<=',' always @(posedge cclk2) begin\n  d0_r<=')
 assert s.count('always @(posedge cclk')==2
 (P/(n+'.v')).write_text(s)
 if t!='pipe_mux4':
  wrapper=(S/('wrap_'+t+'.v')).read_text().replace('pipe_mux4 u_original','gated_mux4 u_original').replace(t+' u_optimized',n+' u_optimized').replace('input  wire              clk,','input  wire              clk,\n    input wire coef_vld,').replace('.clk(clk), .sel(sel),','.clk(clk), .coef_vld(coef_vld), .sel(sel),')
  (P/('wrap_'+n+'.v')).write_text(wrapper)
# actual ASAP7 statetable low latch, output CLK & IQ
(P/'icg_model.v').write_text("""module ICGx4_ASAP7_75t_R(CLK, ENA, SE, GCLK);
 input CLK, ENA, SE;
 output GCLK;
 reg IQ;
 always @(CLK or ENA or SE) if (!CLK) IQ = ENA | SE;
 assign GCLK = CLK & IQ;
endmodule
""")
