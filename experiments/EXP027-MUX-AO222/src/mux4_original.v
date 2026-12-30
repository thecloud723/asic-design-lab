`timescale 1ns/1ps

module mux4_original (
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

    // Four MUX2 data branches.
    wire signed [7:0] d0 = sel_r ? nc3_r : 8'sd0;
    wire signed [7:0] d1 = sel_r ? nc2_r : c_r;
    wire signed [7:0] d2 = sel_r ? nc_r  : c2_r;
    wire signed [7:0] d3 = sel_r ? 8'sd0 : c3_r;

    // MUX4 selection.
    reg signed [7:0] mux_out;
    always @* begin
        case (x_r)
            2'b00: mux_out = d0;
            2'b01: mux_out = d1;
            2'b10: mux_out = d2;
            2'b11: mux_out = d3;
            default: mux_out = 8'sd0;
        endcase
    end

    // Output register. No register between MUX2 and MUX4, and none after MUX4 except y.
    always @(posedge clk)
        y <= mux_out;
endmodule
