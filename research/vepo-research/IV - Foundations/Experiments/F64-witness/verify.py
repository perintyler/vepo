from itertools import combinations, product
from fractions import Fraction
from random import Random

coverage=0
for n in range(1,5):
    base = {0,(2<<n)-1}|{1<<j for j in range(n+1)}
    words = sorted(set(range(2<<n))-base)
    for q in range(3):
        for extra in combinations(words,q):
            V = base|set(extra)
            witnessed=0
            for i in range(n):
                split = (2<<i)-1
                if any((x>>i)&3==3 and x&split in V and x&~split in V for x in V):
                    witnessed += 1
            assert witnessed<=q+1
            coverage+=n
assert coverage<=1800
print('batch cuts',coverage)
for k in range(1,513):
    p=Fraction(1,1<<(k-1).bit_length())
    assert k*p*(1-p)**(k-1)>=Fraction(1,8)
print('isolation checked')
def run(w,rng):
    n=len(w)
    bits=(n-1).bit_length()
    guesses=[[],[]]
    used=0
    lucky=False
    def ask(edges):
        nonlocal used
        used+=1
        marked = {i for e in edges for i in (e,e+1)}
        active = {i for i in range(n) if i in marked and i+1 in marked}
        assert active==edges
        return sum(w[i] for i in active)
    def decode(pool):
        return sum(1<<j for j in range(bits) if ask({e for e in pool if e>>j&1}))
    for residue in range(3):
        order = {i:rng.randrange(1<<bits) for i in range(residue,n,3)}
        pools = [{i for i,v in order.items() if v<1<<j} for j in range(bits+1)]
        values = [ask(pool) for pool in pools]
        ids = [decode(pool) for pool in pools]
        lucky |= any(sum(w[i]!=0 for i in pool)==1 for pool in pools)
        for j,v in enumerate(values):
            if v and ids[j] in pools[j]: guesses[0].append(ids[j])
        for j,v in enumerate(values):
            if v:
                candidate=decode(pools[j])
                if candidate in pools[j]: guesses[1].append(candidate)
                break
    results = [any(ask({i})!=0 for i in g) for g in guesses]
    assert not lucky or all(results)
    assert used<=162
    return results

cases = [w for n in range(1,5) for w in product((-1,0,1),repeat=n) if sum(w)]
for n in [9,18]:
    cases += [tuple(int(i==j) for i in range(n)) for j in range(n)]
    cases += [tuple([-1,1]*(n//2-1)+[1]*(n%2+2)),(1,)*n,tuple([1,-1,0]*(n//3-1)+[1,1,-1])]
assert len(cases)<=160
results = [[run(w,Random(64+i)) for i in range(6)] for w in cases]
print("cases",len(cases),"trials",len(cases)*6)
for j in [0,1]:
    print(j+2,"waves",sum(t[j] for trials in results for t in trials),
          "any",sum(any(t[j] for t in trials) for trials in results))
