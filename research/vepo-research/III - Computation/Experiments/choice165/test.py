from itertools import combinations_with_replacement,combinations,product
from collections import Counter
from functools import cache
stats=Counter()
def step(name,m=1):
    stats[name]+=m
    assert stats.total()<=4000000
def closure(G,x):
    S={x}
    while True:
        T=S|{v for e in G if S.intersection(e) for v in e}
        if T==S:return S
        S=T
def cyclic(G,S):
    return sum(x in S and y in S for x,y in G)>=len(S)
@cache
def seed(G):
    step('states')
    assert seed.cache_info().currsize<400000
    vertices=sorted(set().union(*G))
    bad=set()
    for m in range(2,min(len(vertices),5)):
        for a in combinations(vertices,m):
            step('subsets')
            A=set(a)
            H=[e for e in G if A.intersection(e)]
            if len(H)>5:continue
            I=[e for e in H if set(e)<=A]
            if len(I)>=m and closure(I,a[0])==A:
                for x,y in H:
                    if (x in A)!=(y in A):bad.add((x,y) if x in A else (y,x))
    for x,y in G:
        if (x,y) not in bad:return x,y
        if (y,x) not in bad:return y,x
    raise AssertionError(G)
def optimum(G):
    R=0
    while G:
        S=closure(G,G[0][0])
        I=[e for e in G if e[0] in S]
        R+=min(len(I),len(S))
        G=[e for e in G if e[0] not in S]
    return R
def solve(G,bits):
    labels=set()
    left=list(range(len(G)))
    losses=0
    while left:
        step('regions')
        x,y=seed(tuple(G[j] for j in left))
        i=next(j for j in left if set(G[j])=={x,y})
        left.remove(i)
        step('probe')
        if not bits[i]:continue
        S={x}
        consumed=1
        while True:
            k=next((j for j in left if S.intersection(G[j])),None)
            if k==None:break
            left.remove(k)
            consumed+=1
            step('probe')
            if bits[k]:S.update(G[k])
        if y not in S and cyclic([g for j,g in enumerate(G) if bits[j]],S):
            assert consumed>=6
            losses+=1
        assert not labels.intersection(S)
        labels.update(S)
    gap=optimum([g for i,g in enumerate(G) if bits[i]])-len(labels)
    assert 0<=gap<=losses<=len(G)//6
    return gap
hist=Counter()
for n in range(1,8):
    for G in combinations_with_replacement(combinations(range(4),2),n):
        for bits in product(range(2),repeat=n):
            g=solve(G,bits)
            hist[n,g]+=1
    print('size',n,hist,stats,flush=True)
for n in range(1,8):
    for G in combinations_with_replacement(combinations(range(5),2),n):
        seed(G)
for G in (tuple(sorted(((0,1),(0,2),(1,2))*2)),tuple(combinations(range(4),2))):
    for a,b in G:
        for x,y in [(a,b),(b,a)]:
            H=[e for e in G if y not in e]
            S=closure(H,x)
            assert cyclic(H,S)
            assert optimum(H+[(x,y)])==len(S)+1
            step('trap')
print('final',stats,hist)

