from outside537 import *
from itertools import product
from random import Random
rng=Random(537)
u=Work()
def check(n,C):
    order=list(range(1,n+1))
    rng.shuffle(order)
    I=compile_index(set(order),C,order,Work())
    worlds=[x for x in product([0,1],repeat=n) if all(any(x[abs(j)-1]==(j>0) for j in r) for r in C)]
    assert len(worlds)==I[0]
    if not worlds:return 0
    z=outside(C,order,I,u)
    assert z=={i:sum(x[i-1] for x in worlds) for i in order}
    return len(worlds)
assert check(5,[])==32
assert check(3,[(1,2),(-1,-2)])==4
assert check(4,[(1,),(1,2),(3,4),(-2,-3)])==4
num=0
for _ in range(480):
    n=rng.randint(1,8)
    C=[tuple(rng.choice([-1,1])*j for j in rng.sample(range(1,n+1),rng.randint(1,min(4,n)))) for _ in range(rng.randrange(16))]
    num+=check(n,C)
print(num,dict(u))
