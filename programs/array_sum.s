# stores 3 numbers, then loops over them and adds them up. x5 ends up as 60
  addi x1, x0, 10
  sw   x1, 0(x0)
  addi x1, x0, 20
  sw   x1, 4(x0)
  addi x1, x0, 30
  sw   x1, 8(x0)
  addi x2, x0, 0
  addi x3, x0, 12
loop:
  lw   x4, 0(x2)
  add  x5, x5, x4
  addi x2, x2, 4
  beq  x2, x3, halt
  beq  x0, x0, loop
