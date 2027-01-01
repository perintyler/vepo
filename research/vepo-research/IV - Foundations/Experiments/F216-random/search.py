from itertools import combinations,combinations_with_replacement
from math import comb
from functools import cache
from random import Random
ops=0
def step():
    global ops
    assert ops<505000
    ops+=1
def run(V,k,R,n,degree):
    def U(t):return comb(n,2)-comb(n-t,2)
    def count(A):return sum(A&e==e for e in R)
    @cache
    def game(good,bad):
        step()
        if (good|bad).bit_count()==k:return U(count(good))
        return max(game(good|1<<i,bad)+game(good,bad|1<<i) for i in range(V) if not (good|bad)>>i&1)
    A=game(0,0)
    F=M=0
    for C in combinations(range(V),k):
        step()
        mask=sum(1<<i for i in C)
        M=max(M,count(mask))
        F=max(F,sum(U(count(item)) for item in range(mask+1) if not item&~mask))
    if not F:return 0
    assert A>=F
    # Multiply the independent-binomial upper bound E C(Bin(M,1/2)) by 8.
    bound=4*M*(n-1)-M*(M-1)
    assert 8*A<=bound*(1<<k)
    if len(set(R))==len(R):
        assert A<=F<<(degree-1)
    return A/F
rng=Random(216)
for V,r,k in ((4,2,3),(5,2,3),(5,3,4),(6,2,4),(6,3,5)):
    E=[sum(1<<i for i in c) for c in combinations(range(V),r)]
    for mult in (False,True):
        best=0
        for j in range(75):
            if mult:R=rng.choices(E,k=rng.randint(2,9))
            else:R=rng.sample(E,rng.randint(2,len(E)))
            best=max(best,run(V,k,R,len(R),r))
        print(V,r,k,mult,best,ops,flush=True)
