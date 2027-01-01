from couple845 import match
from itertools import permutations
from collections import Counter
from random import Random
rng=Random(845)
ops=0
for _ in range(350):
    n=rng.randrange(1,7)
    x,y=[[rng.randrange(7) for j in range(n)] for i in range(2)]
    a,b,c=rng.randrange(6),rng.randrange(6),rng.randrange(12)
    scores=[sum(i-b<=j<=min(i+a,c-i) for i,j in zip(x,p)) for p in permutations(y)]
    ops+=len(scores)*n
    assert match(Counter(x),Counter(y),a,b,c)==max(scores)
assert ops<=2000000
for n in range(1,12):
    A=[0,2**n-1]
    B=[0]
    y=A[-1]
    assert (A[0]^B[0]).bit_count()==0 and min((y^a).bit_count() for a in A)==0 and min((y^b).bit_count() for b in B)==n
print(ops)
