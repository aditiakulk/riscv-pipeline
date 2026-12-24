# tiny assembler + reference model for the 6 instructions this cpu supports.
# the reference model runs one instruction at a time with no pipeline, so it
# can't have pipeline bugs. if the cpu disagrees with it, the cpu is wrong.


def reg(name):
    n = int(name.removeprefix("x"))
    assert name.startswith("x") and 0 <= n < 32, f"bad register {name}"
    return n


# one instruction as text ("lw x5, 4(x2)") -> 32 bit word
def encode(line, labels, pc):
    op, *args = line.replace(",", " ").replace("(", " ").replace(")", " ").split()
    if op in ("add", "sub"):
        rd, rs1, rs2 = map(reg, args)
        return (0x20 if op == "sub" else 0) << 25 | rs2 << 20 | rs1 << 15 | rd << 7 | 0x33
    if op in ("addi", "lw"):
        rd, rs1, imm = (args[0], args[1], args[2]) if op == "addi" else (args[0], args[2], args[1])
        imm = int(imm)
        assert -2048 <= imm < 2048, f"immediate too big: {line}"
        f3, opcode = (0, 0x13) if op == "addi" else (2, 0x03)
        return (imm & 0xFFF) << 20 | reg(rs1) << 15 | f3 << 12 | reg(rd) << 7 | opcode
    if op == "sw":
        rs2, imm, rs1 = reg(args[0]), int(args[1]) & 0xFFF, reg(args[2])
        return (imm >> 5) << 25 | rs2 << 20 | rs1 << 15 | 2 << 12 | (imm & 0x1F) << 7 | 0x23
    if op == "beq":
        off = labels[args[2]] - pc
        bit = lambda hi, lo: (off >> lo) & ((1 << (hi - lo + 1)) - 1)  # noqa: E731
        return (bit(12, 12) << 31 | bit(10, 5) << 25 | reg(args[1]) << 20 | reg(args[0]) << 15
                | bit(4, 1) << 8 | bit(11, 11) << 7 | 0x63)
    raise ValueError(f"unknown instruction: {line}")


# returns (words, source line for each word)
def assemble(text):
    lines, labels = [], {}
    for raw in text.splitlines():
        line = raw.split("#")[0].strip()
        if line.endswith(":"):
            labels[line[:-1]] = len(lines) * 4
        elif line:
            lines.append(" ".join(line.split()))
    # every program ends by branching to itself so the pc doesn't run off the end
    labels["halt"] = len(lines) * 4
    lines.append("beq x0, x0, halt")
    assert len(lines) <= 64, "imem only holds 64 instructions"
    return [encode(line, labels, i * 4) for i, line in enumerate(lines)], lines


def run_model(words, max_steps=5000):
    regs, mem, pc, steps = [0] * 32, [0] * 64, 0, 0
    signed = lambda v, bits: v - (1 << bits) if v >> (bits - 1) else v  # noqa: E731
    while steps < max_steps:
        w = words[pc // 4]
        op, rd, rs1, rs2 = w & 0x7F, w >> 7 & 31, w >> 15 & 31, w >> 20 & 31
        a, b, out, next_pc = regs[rs1], regs[rs2], None, pc + 4
        if op == 0x33:
            out = a - b if w >> 30 & 1 else a + b
        elif op == 0x13:
            out = a + signed(w >> 20, 12)
        elif op == 0x03:
            out = mem[(a + signed(w >> 20, 12) & 0xFF) >> 2]
        elif op == 0x23:
            mem[(a + signed((w >> 25) << 5 | rd, 12) & 0xFF) >> 2] = b
        elif op == 0x63 and a == b:
            off = (w >> 31) << 12 | (w >> 7 & 1) << 11 | (w >> 25 & 0x3F) << 5 | (w >> 8 & 0xF) << 1
            next_pc = pc + signed(off, 13)
            if next_pc == pc:
                return regs, mem, steps
        if out is not None and rd:
            regs[rd] = out & 0xFFFFFFFF
        pc = next_pc
        steps += 1
    raise RuntimeError("program never halted")
