`timescale 1ns/1ps

// Synthesis comparison top: both DUTs share exactly the same inputs.
module syn_top (
    input  wire              clk,
    input wire coef_vld,
    input  wire              sel,
    input  wire [1:0]        x,
    input  wire signed [7:0] c,
    input  wire signed [7:0] c2,
    input  wire signed [7:0] c3,
    input  wire signed [7:0] nc,
    input  wire signed [7:0] nc2,
    input  wire signed [7:0] nc3,
    output wire signed [7:0] y_original,
    output wire signed [7:0] y_optimized
);
    gated_mux4 u_original (
        .clk(clk), .coef_vld(coef_vld), .sel(sel), .x(x),
        .c(c), .c2(c2), .c3(c3), .nc(nc), .nc2(nc2), .nc3(nc3),
        .y(y_original)
    );

    gated_ao_explicit u_optimized (
        .clk(clk), .coef_vld(coef_vld), .sel(sel), .x(x),
        .c(c), .c2(c2), .c3(c3), .nc(nc), .nc2(nc2), .nc3(nc3),
        .y(y_optimized)
    );
endmodule
