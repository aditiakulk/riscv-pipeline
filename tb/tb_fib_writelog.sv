`timescale 1ns/1ps
module tb_fib_writelog;

    logic clk, rst;
    cpu_top dut (.clk(clk), .rst(rst));
    always begin clk = 0; #5; clk = 1; #5; end

    integer cyc;

    initial begin
        rst = 1;
        @(posedge clk);
        @(posedge clk);
        rst = 0;
        cyc = 0;

        repeat (250) begin
            @(posedge clk);
            cyc = cyc + 1;
            // Log every real register write as it commits
            if (dut.wb_reg_write && dut.wb_rd_addr != 0) begin
                $display("cyc=%0d WRITE x%0d <= %0d   (PC in WB stage came from mem_wb, wb_rd=%0d)",
                    cyc, dut.wb_rd_addr, dut.wb_write_data, dut.wb_rd_addr);
            end
            // Also log every taken branch
            if (dut.branch_taken_comb) begin
                $display("cyc=%0d BRANCH TAKEN -> target=%0d", cyc, dut.branch_target);
            end
        end

        $display("\n=== Final register values ===");
        $display("x1=%0d x2=%0d x3=%0d x4=%0d",
            dut.regfile_inst.registers[1], dut.regfile_inst.registers[2],
            dut.regfile_inst.registers[3], dut.regfile_inst.registers[4]);

        $finish;
    end

endmodule
