from all445 import *
from random import Random
r=Random(445)
for i in range(500):
    points=[(0,r.randint(1,30)),(r.randint(1,30),0)]+[(r.randrange(1,30),r.randrange(1,30)) for _ in range(6)]
    g=hull(points)
    for a,b in points:
        x,y=relax(g,a,b)
        assert x<=a and y<=b
    assert hull(pareto(points))==g
print("500 relaxations checked")
