import residual as g
from residual import *
for a,b in product(range(2),repeat=2):
    H=((put(put(E,0,0),2,1),put(E,0,b),put(E,0,0)),(put(E,0,0),put(put(E,0,0),2,1),put(E,0,1)))
    print(a,b,ok((E,)*3,H,8))
print(g.steps+solve.steps)
