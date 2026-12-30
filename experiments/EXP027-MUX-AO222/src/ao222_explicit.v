`timescale 1ns/1ps

module ao222_explicit (
    input  wire              clk,
    input  wire              sel,
    input  wire [1:0]        x,
    input  wire signed [7:0] c,
    input  wire signed [7:0] c2,
    input  wire signed [7:0] c3,
    input  wire signed [7:0] nc,
    input  wire signed [7:0] nc2,
    input  wire signed [7:0] nc3,
    output reg  signed [7:0] y
);
    // Input registers: identical boundary for both implementations.
    reg signed [7:0] c_r, c2_r, c3_r, nc_r, nc2_r, nc3_r;
    reg sel_r;
    reg [1:0] x_r;

    always @(posedge clk) begin
        c_r   <= c;
        c2_r  <= c2;
        c3_r  <= c3;
        nc_r  <= nc;
        nc2_r <= nc2;
        nc3_r <= nc3;
        sel_r <= sel;
        x_r   <= x;
    end

    // Three MUX2 data branches; zero-valued branches are removed.
    wire signed [7:0] d0 = sel_r ? nc3_r : c_r;
    wire signed [7:0] d1 = sel_r ? nc2_r : c2_r;
    wire signed [7:0] d2 = sel_r ? nc_r  : c3_r;

    // 2-bit select to one-hot/zero-hot decode.
    wire [2:0] xp;
    assign xp[0] = sel_r ? (x_r == 2'b00) : (x_r == 2'b01);
    assign xp[1] = sel_r ? (x_r == 2'b01) : (x_r == 2'b10);
    assign xp[2] = sel_r ? (x_r == 2'b10) : (x_r == 2'b11);

    // Boolean equivalent of three-way AO222 selection.
    wire signed [7:0] ao_out;
    genvar k;
    generate for(k=0;k<8;k=k+1) begin: g_ao
        AO222x2_ASAP7_75t_R u_ao(.A1(d0[k]),.A2(xp[0]),.B1(d1[k]),.B2(xp[1]),.C1(d2[k]),.C2(xp[2]),.Y(ao_out[k]));
    end endgenerate

    // Output register; same pipeline latency as original.
    always @(posedge clk)
        y <= ao_out;
endmodule
