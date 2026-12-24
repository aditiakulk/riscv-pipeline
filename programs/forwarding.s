# every instruction needs the one right before it, and it never has to stall
  addi x1, x0, 5
  addi x2, x1, 3
  add  x3, x1, x2
  sub  x4, x3, x1
  add  x5, x4, x3
