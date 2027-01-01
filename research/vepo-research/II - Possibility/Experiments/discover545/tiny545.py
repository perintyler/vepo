from discover545 import *
w=Work()
T=[[(1,)],[(2,)],[(3,)]]
C=[(-1,-2),(-2,-3)]
assert prove(C,T,[2,3,2],discover(C,T,[0,1,2],w),[1,2,3],w)=='gap'
assert prove(C,T,[1,1,1],discover(C,T,[0,1,2],w),[1,2,3],w)=='tie'
rng=Random(545)
report=Counter()
for _ in range(500):
    n=rng.randint(2,8)
    C=[tuple(-i for i in rng.sample(range(1,n+1),rng.randint(2,min(4,n)))) for _ in range(rng.randrange(15))]
    T=[[(i,)] for i in range(1,n+1)]
    W=[rng.randint(1,12) for i in T]
    z=prove(C,T,W,discover(C,T,list(range(n)),w),list(range(1,n+1)),w)
    if isinstance(z,str):report[z]+=1;continue
    report['proved']+=1
    lost,k,x=z
    cost=[sum(d for j,d in enumerate(W) if not b[j]) for b in product([0,1],repeat=n) if all(any(not b[-i-1] for i in c) for c in C)]
    assert min(cost)==sum(W[j] for j in lost) and k==cost.count(min(cost))
print(dict(report),dict(w))
