from itertools import permutations,combinations_with_replacement,product
from pathlib import Path
from random import Random
from fractions import Fraction
from collections import Counter
import passing,os
assert Path(passing.__file__).parent==Path(os.environ['PYTHONPATH'])
rng=Random(257)
cost=0
def tick(n=1):
    global cost
    assert cost+n<=750000
    cost+=n
def components(safe):
    left=set(safe)
    groups={}
    while left:
        todo=[left.pop()]
        for w in todo:
            groups[w]=todo[0]
            for j in range(len(w)-1):
                v=w[:j]+(w[j+1],w[j])+w[j+2:]
                if v in left:left.remove(v);todo.append(v)
    return groups
def valid(w,rule):
    yes,no=rule
    return max(map(w.index,yes),default=-1)>min(map(w.index,no),default=len(w))
def verify(witness,orders,passed):
    tick(len(orders))
    safe={w for w in orders if all(valid(w,rule) for rule in witness.forbidden)}
    assert safe.issuperset(passed)
    g=components(safe)
    assert g[witness.start]!=g[witness.target]
def exhaustive(h):
    free=tuple('xy')
    chain=tuple('tu'[:h])
    orders=[w for w in permutations(free+chain) if tuple(x for x in w if x in chain)==chain]
    pattern=[(g,k) for g in range(h+1) for k in range(4) if (g,k) not in ((0,0),(h,3))]
    def seen(w):
        flags=0
        for i in range(len(w)+1):
            part=w[:i]
            code=(sum(x in part for x in chain),2*('x' in part)+('y' in part))
            if code in pattern:flags|=1<<pattern.index(code)
        return flags
    mask={w:seen(w) for w in orders}
    bad=[]
    for rules in range(1<<len(pattern)):
        tick(len(orders))
        parts=components(w for w in orders if not mask[w]&rules)
        if len(set(parts.values()))>1:bad.append(rules)
    counts=Counter()
    for panel in combinations_with_replacement(orders,3):
        tick(len(bad))
        model=passing.Panel(free,chain,panel)
        witness=model.obstruction()
        union=mask[panel[0]]|mask[panel[1]]|mask[panel[2]]
        assert bool(witness)==any(union&r==0 for r in bad)
        if witness:verify(witness,orders,panel)
        allowed={w for w in orders if not (mask[w]&~union)}
        parts=components(allowed)
        inferred=model.strongest()
        for s,t in combinations_with_replacement(panel,2):
            tick()
            route=inferred.plan(s,t)
            assert route.connected==(parts[s]==parts[t])
            assert inferred.verify(s,t,route)
            w=s
            for j in route.swaps:
                w=w[:j]+(w[j+1],w[j])+w[j+2:]
                assert w in allowed
        counts[bool(witness)]+=1
    print('truth',h,len(bad),sorted(counts.items()))
for h in (1,2):exhaustive(h)
for m,h,trials in [(3,3,400),(4,2,400),(4,3,200)]:
    free=tuple('abcd'[:m])
    chain=tuple('tuv'[:h])
    orders=[w for w in permutations(free+chain) if tuple(x for x in w if x in chain)==chain]
    counts=Counter()
    for _ in range(trials):
        tick()
        passed=tuple(rng.sample(orders,rng.randint(1,7)))
        panel=passing.Panel(free,chain,passed)
        bad=panel.obstruction()
        if bad:verify(bad,orders,passed)
        inferred=panel.strongest()
        route=inferred.plan(passed[0],passed[-1])
        assert inferred.verify(passed[0],passed[-1],route)
        assert route.connected or bad
        counts[bool(bad),route.connected]+=1
    print('seeded',m,h,sorted(counts.items()))

def rate(m,options):
    free=tuple(map(str,range(m)))
    chain=('prepare','release')
    catalog=[passing.parity(free,chain,x) for x in range(m)]
    memo={}
    good=0
    total=0
    for masks in product(*options):
        tick()
        key=tuple(sorted(masks))
        if key not in memo:
            rows=tuple(catalog[x] for x in key)
            memo[key]=passing.Panel(free,chain,rows).obstruction() is None
        good+=memo[key]
        total+=1
    return Fraction(good,total)
for m,d in ((4,2),(8,3)):
    p=rate(m,[range(m)]*(d+1))
    print(m,p)
    assert p==[Fraction(3,8),Fraction(21,64)][d-2]
A=tuple(range(1,7))
B=(7,7,7,*range(8,16))
p=rate(16,[(0,),A,A,B,B])
print(16,p)
assert p==Fraction(16,33)
print(cost)
