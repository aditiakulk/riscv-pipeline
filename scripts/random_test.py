# makes random programs, runs them on the cpu and on the reference model, and
# checks that every register and memory word matches.
#
#   python3 scripts/random_test.py [how_many] [seed]

import random
import sys
import tempfile

from riscv import assemble, run_model
from sim import build, run_cpu


# only uses a few registers and addresses so instructions depend on each other a
# lot. that's what makes forwarding, stalls, and flushes actually happen.
# branches only go forward, so every program is guaranteed to finish.
def random_program(rng, size=50):
    r = lambda: f"x{rng.randrange(6)}"  # noqa: E731  x0 on purpose, it's a good edge case
    lines = []
    for i in range(size):
        lines.append(f"L{i}:")
        op = rng.choice(["add", "sub", "addi", "lw", "lw", "sw", "beq"])
        if op in ("add", "sub"):
            lines.append(f"{op} {r()}, {r()}, {r()}")
        elif op == "addi":
            lines.append(f"addi {r()}, {r()}, {rng.randint(-20, 20)}")
        elif op == "beq":
            lines.append(f"beq {r()}, {r()}, L{min(size - 1, i + rng.randint(1, 5))}" if i < size - 1 else "add x0, x0, x0")
        else:
            lines.append(f"{op} {r()}, {rng.randrange(8) * 4}(x0)")
    return "\n".join(lines)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    instructions = cycles = stalls = flushed = 0

    with tempfile.TemporaryDirectory() as tmp:
        sim = build(f"{tmp}/sim")
        for i in range(count):
            text = random_program(rng)
            words, _ = assemble(text)
            regs, mem, steps = run_model(words)
            cpu = run_cpu(sim, words)
            if cpu["cycles"] is None or cpu["regs"] != regs or cpu["mem"] != mem:
                print(f"FAIL: program {i} doesn't match the reference model\n{text}")
                sys.exit(1)
            instructions += steps
            cycles += cpu["cycles"]
            stalls += cpu["stalls"]
            flushed += cpu["flushed"]

    print(f"PASS: {count} random programs match the reference model")
    print(f"{instructions} instructions, {stalls} stall cycles, {flushed} flushed, CPI {cycles / instructions:.2f}")


if __name__ == "__main__":
    main()
