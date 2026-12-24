#!/bin/bash
# runs every testbench, then random programs against the reference model
set -e
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

for tb in tb/tb_*.sv; do
  # these ones just print signals, there's nothing to pass or fail
  case $tb in *debug*|*writelog*|*trace*) continue ;; esac
  iverilog -g2012 -o "$tmp/sim" rtl/*.sv "$tb"
  (cd "$tmp" && vvp -n sim) > "$tmp/out"
  if grep -q FAIL "$tmp/out" || ! grep -q PASS "$tmp/out"; then
    echo "FAIL: $tb"
    cat "$tmp/out"
    exit 1
  fi
  echo "PASS: $tb ($(grep -c PASS "$tmp/out") checks)"
done
python3 scripts/random_test.py "${1:-500}"
