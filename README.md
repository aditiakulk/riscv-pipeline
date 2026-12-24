# RISC-V Pipelined CPU

A 5-stage pipelined RISC-V processor core implemented in SystemVerilog, with full 
data and control hazard handling, verified via testbench, and taken through a 
complete open-source physical design flow.

**[Pipeline viewer](https://aditiakulk.github.io/riscv-pipeline/)**: step through programs 
running on the CPU, one clock cycle at a time.

## Architecture

- **Stages:** IF → ID → EX → MEM → WB
- **ISA subset:** ADD, SUB, ADDI, LW, SW, BEQ (sufficient to execute real programs)
- **Hazard handling:** Forwarding unit (EX/MEM and MEM/WB bypass paths), load-use 
  stall detection, branch flush on taken branches
- **Verification:** Per-module testbenches + full fibonacci integration test 
  (x1=21, x2=34, x3=0 — all correct)

## Testing

```
brew install icarus-verilog    # or apt install iverilog
scripts/run_tests.sh
```

This runs every module testbench, then 500 random programs. Each one runs on the CPU 
and on a simple reference model in Python that does one instruction at a time, and 
every register and memory word has to match.

The random programs also showed how often the CPU stalled when it didn't need to. The 
decoder always outputs bits 24:20 as rs2, but for ADDI and LW those bits are part of 
the immediate, so the hazard unit was sometimes comparing a number to a register. On 
the same 500 programs, fixing that took stall cycles from 1,593 to 905 (43% fewer).

## Physical Design (OpenLane / Sky130A PDK)

ALU module synthesized and laid out through a complete RTL-to-GDSII flow:

| Metric | Value |
|--------|-------|
| Standard cells | 522 |
| Cell area | 4,707 µm² |
| Die area | 108 × 118 µm |
| Critical path delay | ~5.8 ns (~170 MHz) |
| DRC violations | 0 |
| LVS status | Clean |
| Antenna violations | 0 |

## Tools

- **Simulation:** Icarus Verilog 13.0
- **Synthesis & P&R:** OpenLane v1.0.2 (Yosys + OpenROAD)
- **PDK:** SkyWater Sky130A (130nm)

## Repository Structure

- `rtl/` — SystemVerilog source files
- `tb/` — Testbenches for each module and full integration
- `programs/` — Assembly programs for the viewer
- `scripts/` — Assembler, reference model, random tests, trace generator
- `docs/` — Pipeline viewer
