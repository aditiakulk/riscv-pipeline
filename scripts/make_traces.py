# runs programs/ on the real cpu and saves what every stage did on every cycle.
# the viewer in docs/ just plays this back, it doesn't simulate anything itself.
#
#   python3 scripts/make_traces.py

import json
import tempfile

from riscv import assemble, run_model
from sim import ROOT, build, run_cpu

PROGRAMS = [
    ("forwarding", "Forwarding"),
    ("load_use", "Load-use stall"),
    ("fibonacci", "Fibonacci loop"),
    ("array_sum", "Array sum"),
]


def main():
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        sim = build(f"{tmp}/sim")
        for name, title in PROGRAMS:
            text = (ROOT / f"programs/{name}.s").read_text()
            words, lines = assemble(text)
            regs, _, steps = run_model(words)
            cpu = run_cpu(sim, words, trace=True)
            assert cpu["regs"] == regs, f"{name} got the wrong answer"

            cycles = []
            for f in cpu["trace"]:
                fetch, in_id, in_ex, in_mem, in_wb = map(int, f[:5])
                cycles.append({
                    "stages": [fetch // 4 if fetch < len(words) * 4 else None,
                               *(s // 4 if 0 <= s < len(words) * 4 else None for s in (in_id, in_ex, in_mem, in_wb))],
                    "stall": f[6] == "1",
                    "flush": f[7] == "1",
                    "fwd": [f[8], f[9]],
                    "write": [int(f[11]), int(f[12])] if f[10] == "1" and f[11] != "0" else None,
                })
            out.append({
                "title": title,
                "about": text.splitlines()[0].lstrip("# "),
                "code": lines,
                "cycles": cycles,
                "stats": {"instructions": steps, "cycles": cpu["cycles"], "stalls": cpu["stalls"], "flushed": cpu["flushed"]},
            })
            print(f"{title}: {steps} instructions, {cpu['cycles']} cycles, {cpu['stalls']} stalls, {cpu['flushed']} flushed")
    (ROOT / "docs/traces.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
