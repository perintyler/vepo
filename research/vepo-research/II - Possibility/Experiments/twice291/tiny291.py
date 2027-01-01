from twice291 import *
p={1:0,2:1,3:0,4:2,5:0}
C=[(-i,i+1)for i in range(1,5)]
assert attempt(p,C,1,6,1)[0]=='unsat'
assert attempt(p,C,1,3,2)[0]=='sat'
assert attempt(p,C,1,1,2)[0]=='unsat'
assert attempt({1:0,2:1},[(-1,2),(1,-2)],0,2,1)[0]=='unsat'
