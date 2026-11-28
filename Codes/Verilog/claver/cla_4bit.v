// =============================================================================
// Module      : cla_4bit
// Description : 4-bit Sequential Carry Look-Ahead Adder
//               Inputs are registered on the rising edge of clkCLA.
//               Sum and Cout are also registered at the output stage.
//               This sequential architecture allows Vivado to report
//               accurate clock-to-output and propagation delays, making
//               it directly comparable against other adder designs.
//
// Author      : Akash Uchachariya
// Target      : AMD Vivado (Synthesis / Simulation)
// =============================================================================

`timescale 1ns / 1ps

(* dont_touch = "yes" *)
module cla_4bit (
    input  wire        clkCLA,   // Clock – positive-edge triggered
    input  wire        rst,      // Synchronous active-high reset
    input  wire [3:0]  A,        // 4-bit operand A
    input  wire [3:0]  B,        // 4-bit operand B
    input  wire        Cin,      // Carry-in
    output reg  [3:0]  Sum,      // Registered 4-bit sum
    output reg         Cout      // Registered carry-out
);

    // -------------------------------------------------------------------------
    // Stage 1 – Input registers (capture A, B, Cin on clock edge)
    // -------------------------------------------------------------------------
    (* keep = "true" *) reg [3:0] A_reg;
    (* keep = "true" *) reg [3:0] B_reg;
    (* keep = "true" *) reg       Cin_reg;

    always @(posedge clkCLA) begin
        if (rst) begin
            A_reg   <= 4'b0000;
            B_reg   <= 4'b0000;
            Cin_reg <= 1'b0;
        end else begin
            A_reg   <= A;
            B_reg   <= B;
            Cin_reg <= Cin;
        end
    end

    // -------------------------------------------------------------------------
    // Combinational Carry Look-Ahead Logic
    // -------------------------------------------------------------------------
    (* keep = "true" *) wire [3:0] p; // Propagate
    (* keep = "true" *) wire [3:0] g; // Generate
    (* keep = "true" *) wire [4:0] c; // Carry
    (* keep = "true" *) wire [3:0] sum_wire;

    // Calculate Propagate and Generate signals
    assign p = A_reg ^ B_reg;
    assign g = A_reg & B_reg;

    // Calculate Carry signals using look-ahead logic
    assign c[0] = Cin_reg;
    assign c[1] = g[0] | (p[0] & c[0]);
    assign c[2] = g[1] | (p[1] & g[0]) | (p[1] & p[0] & c[0]);
    assign c[3] = g[2] | (p[2] & g[1]) | (p[2] & p[1] & g[0]) | (p[2] & p[1] & p[0] & c[0]);
    assign c[4] = g[3] | (p[3] & g[2]) | (p[3] & p[2] & g[1]) | (p[3] & p[2] & p[1] & g[0]) | (p[3] & p[2] & p[1] & p[0] & c[0]);

    // Calculate Sum
    assign sum_wire = p ^ c[3:0];

    // -------------------------------------------------------------------------
    // Stage 2 – Output registers (capture computed sum on clock edge)
    // -------------------------------------------------------------------------
    always @(posedge clkCLA) begin
        if (rst) begin
            Sum  <= 4'b0000;
            Cout <= 1'b0;
        end else begin
            Sum  <= sum_wire;
            Cout <= c[4];
        end
    end

endmodule
