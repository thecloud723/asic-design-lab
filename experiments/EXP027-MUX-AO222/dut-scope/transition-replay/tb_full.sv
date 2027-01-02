`timescale 1ps/1fs
module tb_compare;
reg clk=0;
always #250 clk=~clk;
reg sel=0,coef_vld=0;
reg [1:0] x=0;
reg signed [7:0] c=0,c2=0,c3=0,nc=0,nc2=0,nc3=0;
wire signed [7:0] y_original,y_optimized;
syn_top dut(.*);
integer n=0,i,j,errors=0,valid=0,updates=0;
reg [7:0] held_c=0;
reg held_s=0;
reg signed [7:0] previous=0, previous2=0;
reg [31:0] rng=32'hc001d00d;
integer power_only,gap_mode;
function [7:0] golden;
 input [7:0] cv;input s;input [1:0] xx;
 integer mult;
 begin mult=xx;if(s)mult=mult-3;golden=cv*mult;end
endfunction
task step;
 input [7:0] cv;input s;input [1:0] xx;input v;
 begin
 @(negedge clk);
 coef_vld=v; c=cv;c2=cv*2;c3=cv*3;nc=-cv;nc2=-cv*2;nc3=-cv*3;
 sel=s;x=xx;
 if(v)begin held_c=cv;held_s=s;updates=updates+1;end
 @(posedge clk);#200;
 if(valid>=2)begin
  if(y_original!==previous2 || y_optimized!==previous2 || y_original!==y_optimized)begin
   errors=errors+1;if(errors<10)$display("FAIL n=%0d ref=%h orig=%h opt=%h",n,previous2,y_original,y_optimized);
  end
  n=n+1;
 end
 previous2=previous;previous=golden(held_c,held_s,xx);valid=valid+1;
 end
endtask
initial begin
 power_only=$test$plusargs("POWER");gap_mode=$test$plusargs("GAPS");
 if(power_only)begin
  $dumpfile("activity.vcd");$dumpvars(0,tb_compare);
  for(i=0;i<16384;i=i+1)begin
   rng={rng[30:0],rng[31]^rng[21]^rng[1]^rng[0]};
   rng={rng[30:0],rng[31]^rng[21]^rng[1]^rng[0]};
   step((i/512)*7+9,(i/512)%2,rng[1:0],i%512==0);
  end
 end else if(gap_mode)begin
  for(i=0;i<2048;i=i+1)begin
   rng={rng[30:0],rng[31]^rng[21]^rng[1]^rng[0]};
   step(rng[15:8],rng[4],rng[1:0],i==0||rng[5:3]==0);
  end
 end else begin
  for(i=0;i<256;i=i+1)for(j=0;j<8;j=j+1)step(i,j[2],j[1:0],1);
 end
 step(0,0,0,0);step(0,0,0,0);
 if(errors) $fatal(1,"FAIL checked=%0d errors=%0d updates=%0d",n,errors,updates);
 else $display("PASS checked=%0d errors=%0d updates=%0d power=%0d gaps=%0d",n,errors,updates,power_only,gap_mode);
 $finish;
end
endmodule
