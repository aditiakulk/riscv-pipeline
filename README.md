# RISC-V Pipelined CPU

A 5-stage pipelined RISC-V processor core implemented in SystemVerilog, with full 
data and control hazard handling, verified via testbench, and taken through a 
complete open-source physical design flow.

## Architecture

- **Stages:** IF → ID → EX → MEM → WB
- **ISA subset:** ADD, SUB, ADDI, LW, SW, BEQ (sufficient to execute real programs)
- **Hazard handling:** Forwarding unit (EX/MEM and MEM/WB bypass paths), load-use 
  stall detection, branch flush on taken branches
- **Verification:** Per-module testbenches + full fibonacci integration test 
  (x1=21, x2=34, x3=0 — all correct)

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
