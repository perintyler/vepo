from dual468 import *
L=Work()
assert charge([3,5,6],{1:1,2:1,4:1},L)==1
r=Random(468)
for _ in range(250):
    W={1<<i:r.randint(1,9) for i in range(7)}
    C={r.randint(1,127) for _ in range(20)}
    optimum=min(sum(W[b] for b in bits(m)) for m in range(128) if all(m&c for c in C))
    assert charge(C,W,L)<=optimum
print(250,dict(L))
