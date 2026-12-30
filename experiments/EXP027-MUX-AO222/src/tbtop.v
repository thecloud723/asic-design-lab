`timescale 1ns/1ps

module tbtop;
    reg clk = 1'b0;
    always #5 clk = ~clk;

    reg sel;
    reg [1:0] x;
    reg signed [7:0] c, c2, c3, nc, nc2, nc3;
    wire signed [7:0] y_original, y_optimized;

    integer i;
    integer errors = 0;

    syn_top u_syn_top (
        .clk(clk), .sel(sel), .x(x),
        .c(c), .c2(c2), .c3(c3), .nc(nc), .nc2(nc2), .nc3(nc3),
        .y_original(y_original), .y_optimized(y_optimized)
    );

    // Drive coefficients as signed 8-bit values derived from C.
    // Arithmetic intentionally wraps/truncates to 8 bits, matching RTL ports.
    task drive_c;
        input integer cv;
        begin
            c   = cv;
            c2  = cv * 2;
            c3  = cv * 3;
            nc  = -cv;
            nc2 = -cv * 2;
            nc3 = -cv * 3;
        end
    endtask

    // Compare registered outputs after nonblocking assignments settle.
    task check_outputs;
        begin
            #1;
            if (y_original !== y_optimized) begin
                $display("ERROR t=%0t sel=%b x=%b original=%0d optimized=%0d",
                         $time, sel, x, y_original, y_optimized);
                errors = errors + 1;
            end
        end
    endtask

    initial begin
        $dumpfile("mux_compare.vcd");
        $dumpvars(0, tbtop);

        sel = 0; x = 0; drive_c(7);
        repeat (3) begin @(posedge clk); check_outputs(); end

        // Exhaust all 8 (sel,x) choices for representative positive/negative C.
        for (i = 0; i < 8; i = i + 1) begin
            sel = i[2];
            x   = i[1:0];
            drive_c(7);
            @(posedge clk); check_outputs();
        end

        for (i = 0; i < 8; i = i + 1) begin
            sel = i[2];
            x   = i[1:0];
            drive_c(-11);
            @(posedge clk); check_outputs();
        end

        // Exercise zero, boundary and wrap-around cases.
        drive_c(0);   sel=0; x=2'b01; @(posedge clk); check_outputs();
        drive_c(42);  sel=1; x=2'b10; @(posedge clk); check_outputs();
        drive_c(-43); sel=0; x=2'b11; @(posedge clk); check_outputs();
        drive_c(127); sel=1; x=2'b00; @(posedge clk); check_outputs();
        drive_c(-128);sel=0; x=2'b10; @(posedge clk); check_outputs();

        // Deterministic pseudo-random stress (same common inputs to both DUTs).
        for (i = 0; i < 100; i = i + 1) begin
            @(negedge clk);
            sel = (i * 7 + 3) & 1;
            x   = (i * 13 + 1) & 3;
            drive_c(((i * 37 + 19) % 256) - 128);
            @(posedge clk); check_outputs();
        end

        if (errors == 0)
            $display("PASS: original and optimized outputs matched for all tests.");
        else
            $display("FAIL: %0d mismatches detected.", errors);

        $finish;
    end
endmodule
