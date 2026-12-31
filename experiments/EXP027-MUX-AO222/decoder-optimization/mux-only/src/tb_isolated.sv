`timescale 1ps/1fs
module tb_iso;
reg clk=0;always #250 clk=~clk;
reg [7:0] md0=0,md1=0,md2=0,md3=0,ad0=0,ad1=0,ad2=0;
reg [1:0] x=0;reg [2:0] xp=0;
wire [7:0] ym,ya;
isolated_mux4 u_mux(.clk(clk),.d0(md0),.d1(md1),.d2(md2),.d3(md3),.x(x),.xp(xp),.y(ym));
isolated_ao222 u_ao(.clk(clk),.d0(ad0),.d1(ad1),.d2(ad2),.d3(8'b0),.x(x),.xp(xp),.y(ya));
integer i,j,n=0,err=0;reg [31:0] rng=32'hc001d00d;
task step(input [7:0] c,input s,input [1:0] xx);
reg [7:0] expected;
begin
@(negedge clk);
md0=s?-3*c:0;md1=s?-2*c:c;md2=s?-c:2*c;md3=s?0:3*c;
ad0=s?-3*c:c;ad1=s?-2*c:2*c;ad2=s?-c:3*c;
x=xx; xp=s?(xx==0?1:xx==1?2:xx==2?4:0):(xx==1?1:xx==2?2:xx==3?4:0);
expected=c*(int'(xx)-(s?3:0));
@(posedge clk);#200;
if(ym!==expected || ya!==expected)begin err=err+1;if(err<10)$display("FAIL %d %h %h %h",n,ym,ya,expected);end
n=n+1;
end endtask
initial begin
if($test$plusargs("POWER"))begin
$dumpfile("activity.vcd");$dumpvars(0,tb_iso);
for(i=0;i<16384;i=i+1)begin rng={rng[30:0],rng[31]^rng[21]^rng[1]^rng[0]};step((i/512)*7+9,(i/512)%2,rng[1:0]);end
end else begin
$dumpfile("exhaustive.vcd");$dumpvars(0,tb_iso);
for(i=0;i<256;i=i+1)for(j=0;j<8;j=j+1)step(i,j[2],j[1:0]);
end
if(err) $fatal(1,"FAIL checked=%0d errors=%0d",n,err); else $display("PASS checked=%0d errors=%0d",n,err);
$finish;
end
endmodule
