# 8 rounds of fibonacci, x2 ends up as 34
  addi x1, x0, 0
  addi x2, x0, 1
  addi x3, x0, 8
loop:
  add  x4, x1, x2
  add  x1, x2, x0
  add  x2, x4, x0
  addi x3, x3, -1
  beq  x3, x0, halt
  beq  x0, x0, loop
