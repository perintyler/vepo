from cover544 import *
from random import Random
w=Work()
assert cover([(0,1)],[1,1],w)[:2]==(1,2)
rng=Random(544)
for _ in range(600):
    n=rng.randint(1,8)
    W=[rng.randint(1,10) for i in range(n)]
    C=[rng.sample(range(n),rng.randint(1,n)) for i in range(rng.randint(0,9))]
    v,k,y=cover(C,W,w)
    vals=[sum(a*b for a,b in zip(bits,W)) for bits in product([0,1],repeat=n) if all(any(bits[i] for i in c) for c in C)]
    assert (v,k)==(min(vals),vals.count(min(vals)))
    assert all(set(y).intersection(c) for c in C)
    assert sum(W[i] for i in y)==v
    H=[tuple((1+i)*rng.choice([-1,1]) for i in c) for c in C]
    if simplify_units(H,w) is None:
        assert not any(all(any(bits[abs(i)-1]==(i>0) for i in c) for c in H) for bits in product([0,1],repeat=n))
print(dict(w))
N,M,D,F=frequencies()
W=[b*abs(N-2*v) for p,t,r,g,b,v in F if 2*v!=N]
for j in [4,6]:
    S=cores[:j]+cores[j+1:]
    print('omit',j,cover(S,W,w)[1:],[[i for i in c if W[i]==min(W[k] for k in c)] for c in S])
