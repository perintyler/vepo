from ends847 import *
from test_source_effects import exhaustive,product,Random,TRUE,valid,labels
rng=Random(846)
keys=range(1,5)
grid=[dict(zip(keys,x)) for x in product([True,False],repeat=4)]
def check(x,y,B,F,K):
    def read(x):
        v=labels(x,{i:q for i,(p,q,c) in enumerate(K)})
        out={}
        for u,d in exhaustive((x,B,F,{},K),grid):
            t=frozenset(u^v)
            out[t]=min(out.get(t,d),d)
        return out
    a,b=read(x),read(y)
    assert a.keys()==b.keys()
    z=solve(x,y,B,F,K,Budget(),(5,6))
    for low,high in [(-1,3),(0,4),(1,5)]:
        assert solve(x,y,B,F,K,Budget(),(low,high))=={(i,j):n for (i,j),n in z.items() if i<=low or i>=high}
    assert z==Counter((a[i],b[i]) for i in a),(x,y,B,F,K,a,b,z)
    return z
def row():return tuple(rng.choice([1,-1,2,-2,3,-3,4,-4,TRUE,-TRUE]) for i in range(rng.randrange(1,4)))
for _ in range(500):
    x,y=rng.choices(grid,k=2)
    B={r for r in [row() for j in range(8)] if valid(x,[r]) and valid(y,[r])}
    F=B|{row() for j in range(rng.randrange(4))}
    K=[(0,row(),1) for j in range(rng.randrange(9))]
    check(x,y,B,F,K)
# Flag 2 hides bit 1 when off. Starts 11 and 01 have distinct visible output.
x={1:True,2:True,3:False,4:False};y=dict(x);y[1]=False
assert check(x,y,set(),{(-2,)},[(0,(2,),1),(0,(1,2),1)])=={(1,1):1}
print('501 grids checked')
