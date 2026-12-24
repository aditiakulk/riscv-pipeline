# builds the cpu and runs programs on it

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(out):
    rtl = sorted(map(str, (ROOT / "rtl").glob("*.sv")))
    subprocess.run(["iverilog", "-g2012", "-o", out, *rtl, ROOT / "tb/tb_trace.sv"], check=True)
    return out


def run_cpu(sim, words, trace=False, cycles=20000):
    with tempfile.NamedTemporaryFile("w", suffix=".hex") as f:
        f.write("\n".join(f"{w:08x}" for w in words))
        f.flush()
        halt = (len(words) - 1) * 4
        cmd = ["vvp", "-n", sim, f"+prog={f.name}", f"+cycles={cycles}", f"+halt={halt}"]
        out = subprocess.run(cmd + ["+trace"] * trace, capture_output=True, text=True, check=True).stdout

    result = {"regs": [0] * 32, "mem": [0] * 64, "trace": [], "cycles": None}
    for line in out.splitlines():
        kind, *f = line.split()
        if kind == "R":
            result["regs"][int(f[0])] = int(f[1], 16)
        elif kind == "M":
            result["mem"][int(f[0])] = int(f[1], 16)
        elif kind == "DONE":
            result["cycles"], result["stalls"], result["flushed"] = map(int, f)
        elif kind == "C":
            result["trace"].append(f)
    return result
