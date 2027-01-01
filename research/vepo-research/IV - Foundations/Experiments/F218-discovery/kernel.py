from itertools import combinations,product
from math import comb
from random import Random
from collections import Counter
def B(j):return comb(j,2)
ops=0
def step():
    global ops
    assert ops<260000
    ops+=1
k=11
N=13
n=B(N+1)
def U(s):return B(n)-B(n-B(s))
def g(s):return U(s+1)-U(s)
M=comb(N,k)
norm=sum(comb(k-1,s)*g(s) for s in range(k) if (k-1-s)%2==0)
assert 2*norm==sum(comb(k-1,s)*g(s) for s in range(k))
rng=Random(218)
for mode in ('blind','adaptive','harvest','reverse','favorable'):
    # Generate a deterministic policy by prefix, using past successes in provider choices.
    actions={}
    def visit(P,Q):
        if len(P)==k:
            return
        fresh=[x for x in range(N) if x not in Q]
        if mode in ('adaptive','favorable'):j=rng.choice(fresh)
        else:j=min(fresh)
        if len(P)==k-1:
            pos=P.count(-1)%2==0
            if mode in ('harvest','favorable') and not pos or mode=='reverse' and pos:j=N
        actions[P]=j
        for z in (-1,1):visit(P+(z,),Q+(j,))
    visit((),())
    def outcome(world):
        P=()
        for _ in range(k):
            P=P+(world[actions[P]],)
        return P
    counts=Counter()
    for world in product((-1,1),repeat=N+1):
        step()
        counts[outcome(world)]+=1
    assert set(counts.values())=={1<<(N+1-k)}
    bonuses=Counter()
    choices=Counter()
    for P in product((-1,1),repeat=k-1):
        step()
        team=tuple(sorted(actions[P[:t]] for t in range(k)))
        if N not in team:
            choices[team]+=1
            bonuses[team]+=(-1)**P.count(-1)*g(P.count(1))
    assert sum(max(0,gain) for gain in bonuses.values())<=norm
    assert sum(max(0,-gain) for gain in bonuses.values())<=norm
    if mode=='harvest':assert sum(bonuses.values())==norm
    H=max(choices,key=choices.get)
    observed=Counter()
    for world in product((-1,1),repeat=N+1):
        step()
        sign=(-1)**sum(world[j]<0 for j in H)
        observed[outcome(world)]+=2+sign
    for P,c in counts.items():
        team=tuple(sorted(actions[P[:t]] for t in range(k)))
        assert observed[P]==c*(2+(team==H)*(-1)**P.count(-1))
    excess=sum((observed[P]-2*c)*U(P.count(1)) for P,c in counts.items())
    assert excess==(1<<(N+1-k))*bonuses[H]
    print(mode,len(choices),sum(bonuses.values()),norm,ops)
