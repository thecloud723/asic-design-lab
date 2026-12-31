from pathlib import Path
P=Path('correct-boundary/src');P.mkdir(parents=True,exist_ok=True)
port="""(input wire clk,sel, input wire [1:0] x,
 input wire signed [7:0] c,c2,c3,nc,nc2,nc3, output reg signed [7:0] y);
 reg signed [7:0] c_r,c2_r,c3_r,nc_r,nc2_r,nc3_r;
 reg sel_r; reg [1:0] x_r,x_rr;
 always @(posedge clk) begin
  c_r<=c; c2_r<=c2; c3_r<=c3; nc_r<=nc; nc2_r<=nc2; nc3_r<=nc3;
  sel_r<=sel; x_r<=x; x_rr<=x_r;
 end
"""
mux=""" reg signed [7:0] d0_r,d1_r,d2_r,d3_r;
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
"""
ao=""" reg signed [7:0] d0_r,d1_r,d2_r;
 reg sel_rr;
 always @(posedge clk) begin
  d0_r<=sel_r?nc3_r:c_r; d1_r<=sel_r?nc2_r:c2_r; d2_r<=sel_r?nc_r:c3_r;
  sel_rr<=sel_r;
 end
 wire [2:0] xp;
"""
decode=""" assign xp[0]=sel_rr?(x_rr==2'b00):(x_rr==2'b01);
 assign xp[1]=sel_rr?(x_rr==2'b01):(x_rr==2'b10);
 assign xp[2]=sel_rr?(x_rr==2'b10):(x_rr==2'b11);
"""
nor=""" wire sn=~sel_rr, an=~x_rr[0], bn=~x_rr[1];
 wire n107,n108,n109;
 OA21x2_ASAP7_75t_R dec190(.A1(an),.A2(sn),.B(bn),.Y(n107));
 OAI21xp33_ASAP7_75t_R dec191(.A1(an),.A2(sn),.B(bn),.Y(n108));
 AOI21xp33_ASAP7_75t_R dec192(.A1(an),.A2(sn),.B(n108),.Y(xp[0]));
 AOI21xp33_ASAP7_75t_R dec193(.A1(an),.A2(sn),.B(bn),.Y(n109));
 NOR2x1_ASAP7_75t_R dec194(.A(n107),.B(n109),.Y(xp[1]));
 OA21x2_ASAP7_75t_R dec195(.A1(an),.A2(sn),.B(n109),.Y(xp[2]));
"""
xor=""" wire sn=~sel_rr, an=~x_rr[0], bn=~x_rr[1];
 wire p,np,t,dx1;
 XOR2x1_ASAP7_75t_R dec_p(.A(an),.B(sn),.Y(p));
 INVx1_ASAP7_75t_R dec_np(.A(p),.Y(np));
 XOR2x1_ASAP7_75t_R dec_t(.A(bn),.B(sn),.Y(t));
 INVx1_ASAP7_75t_R dec_x1(.A(bn),.Y(dx1));
 AND2x2_ASAP7_75t_R dec_o0(.A(bn),.B(p),.Y(xp[0]));
 AND2x2_ASAP7_75t_R dec_o1(.A(t),.B(np),.Y(xp[1]));
 AND2x2_ASAP7_75t_R dec_o2(.A(dx1),.B(p),.Y(xp[2]));
"""
end=""" wire signed [7:0] ao_out;
 genvar k;
 generate for(k=0;k<8;k=k+1) begin:g_ao
  AO222x2_ASAP7_75t_R u_ao(.A1(d0_r[k]),.A2(xp[0]),.B1(d1_r[k]),.B2(xp[1]),.C1(d2_r[k]),.C2(xp[2]),.Y(ao_out[k]));
 end endgenerate
 always @(posedge clk) y<=ao_out;
endmodule
"""
free=""" wire signed [7:0] ao_out=(d0_r & {8{xp[0]}})|(d1_r & {8{xp[1]}})|(d2_r & {8{xp[2]}});
 always @(posedge clk) y<=ao_out;
endmodule
"""
variants={'pipe_mux4':mux,'pipe_ao_free':ao+decode+free,'pipe_ao_explicit':ao+decode+end,'pipe_ao_nor':ao+nor+end,'pipe_ao_xor':ao+xor+end}
for top,body in variants.items(): (P/(top+'.v')).write_text('module '+top+port+body)
# same testbench as previous with one more pipeline stage and 2 flush cycles;
# each pair separately uses independent golden computation.
base=Path('src/tb_postroute.sv').read_text()
base=base.replace('expected=0, previous=0;','expected=0, previous=0, previous2=0;')
base=base.replace('if(valid!=0)', 'if(valid>=2)').replace('!==previous','!==previous2').replace('n,previous,y_original','n,previous2,y_original')
base=base.replace('previous=golden(cv,s,xx); valid=1;','previous2=previous; previous=golden(cv,s,xx); valid=valid+1;')
base=base.replace(' step(0,0,0);',' step(0,0,0); step(0,0,0);')
(P/'tb_pipeline.sv').write_text(base)
for top in list(variants)[1:]:
 (P/('wrap_'+top+'.v')).write_text(Path('src/syn_top_explicit.v').read_text().replace('mux4_original u_original','pipe_mux4 u_original').replace('ao222_explicit u_optimized',top+' u_optimized'))
