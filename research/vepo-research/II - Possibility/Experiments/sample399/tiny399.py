from sample399 import *
w=Work()
assert repair([1,2],[(1,2),(-1,2),(-1,-2)],set(),w)=={2} and w['nodes']==3
r=Random(399)
total=0
for j in range(150):
    V=list(range(1,5+j%6))
    R=[tuple(x*r.choice([-1,1])for x in r.sample(V,r.randint(1,4)))for _ in range(j%20)]
    b={i for i in V if r.randrange(2)}
    X=repair(V,R,b,w)
    oracle=False
    for row in product([0,1],repeat=len(V)):
        total+=1
        oracle|=valid({v for v,z in zip(V,row)if z},R)
    assert (X is not None)==oracle and (not oracle or valid(X,R))
print('matched',total,w)
