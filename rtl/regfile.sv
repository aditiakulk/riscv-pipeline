// regfile.sv
// 32 registers, 32 bits each. Two combinational read ports (rs1, rs2),
// one synchronous write port (rd). Register 0 is hardwired to zero,
// matching the RISC-V spec.
//
// Write-through bypass: if this same cycle is writing the register we're
// reading, forward the write data directly instead of the stale
// (pre-write) array contents. Without this, an instruction whose producer
// is exactly 3 instructions earlier reads a stale value -- the producer's
// WB and the consumer's ID land on the exact same clock edge, so the
// consumer's combinational read loses the race against the write's
// nonblocking assignment. This distance is too far for EX/MEM forwarding
// (1-instruction gap) or MEM/WB forwarding (2-instruction gap) to catch,
// since by the time the consumer reaches EX the producer has already
// fully retired out of the pipeline. This bypass closes that gap.

module regfile (
    input  logic        clk,
    input  logic        we,           // write enable
    input  logic [4:0]  rs1_addr,     // source register 1 address
    input  logic [4:0]  rs2_addr,     // source register 2 address
    input  logic [4:0]  rd_addr,      // destination register address
    input  logic [31:0] rd_data,      // data to write into rd
    output logic [31:0] rs1_data,     // value read from rs1
    output logic [31:0] rs2_data      // value read from rs2
);

    logic [31:0] registers [31:0];

    // Reads are combinational. x0 is hardwired to 0 regardless of what's
    // stored. If we're writing rd this same cycle and reading the same
    // address, forward rd_data directly instead of the array (which won't
    // reflect this write until the next cycle).
    assign rs1_data = (rs1_addr == 5'b0) ? 32'b0 :
                       (we && rd_addr == rs1_addr) ? rd_data :
                       registers[rs1_addr];
    assign rs2_data = (rs2_addr == 5'b0) ? 32'b0 :
                       (we && rd_addr == rs2_addr) ? rd_data :
                       registers[rs2_addr];

    // Write is synchronous (on clock edge), and only happens if we=1
    // and we're not trying to write to x0.
    always_ff @(posedge clk) begin
        if (we && rd_addr != 5'b0) begin
            registers[rd_addr] <= rd_data;
        end
    end

endmodule
