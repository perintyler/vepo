from compact488 import *
from itertools import permutations
from random import Random
rng=Random(488)
count=0
for seq in [bytes(r) for k in range(7) for r in permutations(range(6),k)]+[bytes(rng.sample(range(128),rng.randint(1,128))) for _ in range(1000)]:
    q=prefix(seq)
    assert restore(q,set(seq))==seq
    assert all(restore(q[:j]+b'\0',set(seq))!=seq for j in range(len(q)-1))
    count+=1
assert prefix(b'\1\2')==prefix(b'\0\2')==b'\0'
assert restore(b'\0',{1,2})!=restore(b'\0',{0,2})
print(count)
