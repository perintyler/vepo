from itertools import product,permutations
from random import Random
from collections import Counter
rng=Random(701)
C=Counter()
def emit(p,x):
    return ''.join(words[x[i]] for i,words in p)
for _ in range(2000):
    n=rng.randint(1,5)
    A=[(i,[''.join(rng.choices('ab',k=rng.randrange(4))) for _ in range(3)]) for i in range(n)]
    B=rng.sample(A,n)
    if rng.randrange(2):
        j=rng.randrange(n)
        B[j]=(B[j][0],rng.sample(B[j][1],3))
    same=small=True
    for x in product(range(3),repeat=n):
        bad=emit(A,x)!=emit(B,x)
        C['assignments']+=1
        same&=not bad
        if sum(v!=0 for v in x)<=2:
            C['small']+=1
            small &=not bad
    assert same==small
    C['equal']+=same
print(C)
