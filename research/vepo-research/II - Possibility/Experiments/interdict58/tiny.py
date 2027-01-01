from fault import search
from collections import Counter
from itertools import product
from random import Random
r=Random(5801)
w=Counter()
for _ in range(100):
    n=r.randint(1,8)
    # downward shifted family within each chain
    groups=[r.randrange(3) for i in range(n)]
    chains=[tuple(i for i in range(n) if groups[i]==g) for g in sorted(set(groups))]
    prices=[r.randint(-3,3) for i in range(n)]
    for row in chains:
        for i,k in zip(row,sorted(prices[i] for i in row)): prices[i]=k
    target=r.randint(0,n)
    cap=r.randint(-4,5)
    sets=[frozenset(i for i,v in enumerate(x) if v) for x in product(range(2),repeat=n)]
    w['subsets']+=len(sets)
    feasible=[s for s in sets if len(s)>=target and sum(prices[i] for i in s)<=cap]
    def oracle(dead):
        for s in feasible:
            w['probes']+=1
            assert w['probes']<=10**6
            if not s&dead: return s
    got=search(oracle,chains,4,w)
    answer=min((len(s) for s in sets if len(s)<=4 and oracle(s) is None),default=None)
    assert answer==(None if got is None else len(got))
assert w['subsets']<=150000
print(w)
