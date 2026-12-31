`timescale 1ps/1fs
module tb_compare;
reg clk=0;
always #250 clk=~clk;
reg sel=0;
reg [1:0] x=0;
reg signed [7:0] c=0,c2=0,c3=0,nc=0,nc2=0,nc3=0;
wire signed [7:0] y_original,y_optimized;
syn_top dut(.*);
integer n=0,i,j,errors=0,valid=0;
reg signed [7:0] expected=0, previous=0, previous2=0;
reg [31:0] rng=32'hc001d00d;
integer power_only;
task drive;
 input [7:0] cv;
 input s;
 input [1:0] selx;
 begin
  c=cv; c2=cv*2; c3=cv*3; nc=-cv; nc2=-cv*2; nc3=-cv*3;
  sel=s; x=selx;
 end
endtask
function [7:0] golden;
 input [7:0] cv;
 input s; input [1:0] xx;
 integer mult;
 begin mult=xx; if(s) mult=mult-3; golden=cv*mult; end
endfunction
task step;
 input [7:0] cv;
 input s;
 input [1:0] xx;
 begin
   @(negedge clk); drive(cv,s,xx);
   @(posedge clk); #200;
   if(valid>=2) begin
     if(y_original!==previous2 || y_optimized!==previous2 || y_original!==y_optimized) begin
       errors=errors+1; if(errors<10) $display("FAIL n=%0d ref=%h orig=%h opt=%h",n,previous2,y_original,y_optimized);
     end
     n=n+1;
   end
   previous2=previous; previous=golden(cv,s,xx); valid=valid+1;
 end
endtask
initial begin
 power_only=$test$plusargs("POWER");
 if(power_only) begin
   $dumpfile("activity.vcd"); $dumpvars(0,tb_compare);
   for(i=0;i<16384;i=i+1) begin
     rng={rng[30:0],rng[31]^rng[21]^rng[1]^rng[0]};
     // Coefficients/sign change once per 512 cycles; x changes every cycle.
     step((i/512)*7+9, (i/512)%2, rng[1:0]);
   end
 end else begin
   $dumpfile("exhaustive.vcd"); $dumpvars(0,tb_compare);
   for(i=0;i<256;i=i+1) for(j=0;j<8;j=j+1) step(i,j[2],j[1:0]);
 end
 step(0,0,0); step(0,0,0);
 if(errors!=0) $fatal(1,"FAIL checked=%0d errors=%0d",n,errors);
 else $display("PASS checked=%0d errors=%0d, power_only=%0d",n,errors,power_only);
 $finish;
end
endmodule
