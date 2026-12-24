// tb_trace.sv
// Runs whatever program is passed in and prints what's in every stage on
// every cycle. scripts/ uses this to check the CPU against a reference model
// and to make the traces for the pipeline viewer.
//
//   vvp sim +prog=program.hex +cycles=200 +trace

`timescale 1ns/1ps

module tb_trace;

    logic clk = 0, rst = 1;
    cpu_top dut (.clk(clk), .rst(rst));
    always #5 clk = ~clk;

    // The CPU doesn't carry a valid bit or the PC past EX, so track them here
    // alongside the real pipeline using its own stall and flush signals.
    // -1 means a bubble.
    int id_at = -1, ex_at = -1, mem_at = -1, wb_at = -1;
    int cycles, stalls = 0, flushes = 0, halt_pc, done = 0;
    string prog;

    always @(posedge clk) begin
        if (!rst) begin
            wb_at  <= mem_at;
            mem_at <= ex_at;
            ex_at  <= dut.id_ex_flush ? -1 : id_at;
            if (dut.branch_taken) id_at <= -1;
            else if (!dut.stall)  id_at <= dut.pc_current;
        end
    end

    initial begin
        #1;  // let imem finish loading its default program first
        if (!$value$plusargs("prog=%s", prog)) $fatal(1, "need +prog=file.hex");
        if (!$value$plusargs("cycles=%d", cycles)) cycles = 200;
        if (!$value$plusargs("halt=%d", halt_pc)) halt_pc = -1;
        for (int i = 0; i < 64; i++) dut.imem_inst.mem[i] = 32'h00000013;
        $readmemh(prog, dut.imem_inst.mem);
        for (int i = 0; i < 32; i++) dut.regfile_inst.registers[i] = 0;

        repeat (2) @(negedge clk);
        rst = 0;
        #1;

        for (int c = 0; c < cycles && !done; c++) begin
            if ($test$plusargs("trace"))
                $display("C %0d %0d %0d %0d %0d %0d %b %b %b %b %0d %0d %0d",
                    dut.pc_current, id_at, ex_at, mem_at, wb_at, c,
                    dut.stall, dut.branch_taken, dut.forward_a, dut.forward_b,
                    dut.wb_reg_write, dut.wb_rd_addr, dut.wb_write_data);
            // done once the halt branch makes it to WB
            if (wb_at == halt_pc) done = 1;
            else begin
                stalls  += dut.stall;
                // the halt loop flushes forever, so don't count those
                flushes += (dut.branch_taken && ex_at != halt_pc) ? 2 : 0;
                @(negedge clk);
                #1;
            end
            if (done) $display("DONE %0d %0d %0d", c, stalls, flushes);
        end
        for (int i = 0; i < 32; i++) $display("R %0d %h", i, dut.regfile_inst.registers[i]);
        for (int i = 0; i < 64; i++) $display("M %0d %h", i, dut.dmem_inst.mem[i]);
        $finish;
    end

endmodule
