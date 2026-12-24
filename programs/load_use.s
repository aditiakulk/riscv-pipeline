# a load right before an instruction that needs it, which forwarding alone can't fix
  addi x1, x0, 42
  sw   x1, 0(x0)
  lw   x2, 0(x0)
  add  x3, x2, x2
  addi x4, x3, 1
