from project254 import *
from random import Random
rng=Random(254)
w=Work()
tested=0
for trial in range(240):
    # two disjoint tags with two labels each on extra paths and one label per side on the hub pair
    S=(15,)*4
    L=(1,1,3,3)
    R=(4,4,12,12)
    B=[((0,3),(1,12)),((0,12),(1,3))]
    for i,j in list(combinations(range(4),2))[1:]:
        B.extend(((i,1<<a),(j,1<<b))for a,b in product(range(4),repeat=2)if not rng.randrange(5))
    _,A=make([range(4)]*4,B)
    X,Y=([x for x in product(*map(indices,Q))if not violation(x,B)]for Q in [L,R])
    if not X or not Y:continue
    order=list(product(range(2),range(4)))
    rng.shuffle(order)
    add,z=diagram(S,A,L,R,order,w,{0,1},0)
    assert pushed(add,z,L,R,order,A,w)==Counter(size(route(x,y,A))for x in X for y in Y)
    tested+=len(X)*len(Y)
print(tested,w)
