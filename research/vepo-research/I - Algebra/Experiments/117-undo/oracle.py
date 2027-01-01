from undo import History
from itertools import combinations
from random import Random
from collections import Counter
C=Counter()
rng=Random(117)
def subsets(rows):
    return [frozenset(s) for n in range(len(rows)+1) for s in combinations(rows,n)]
for n in range(7):
    events=frozenset(range(n))
    masks=subsets(events)
    atoms=[(i,None) for i in events]+[(None,i) for i in events]+list(combinations(range(n),2))
    family=subsets(atoms) if n<=3 else [[a for a in atoms if rng.randrange(4)==0] for _ in range(60)]
    for rows in family:
        def emit(mask):
            return tuple((b,d) for b,d in rows if (b is None or b in mask) and d not in mask)
        h=History(n,rows)
        image={k:emit(k) for k in masks}
        good={k:[s for s in masks if image[events-s]==image[k-s]] for k in masks if image[k]==image[events]}
        assert h.core==frozenset.intersection(*good.keys())
        for k,valid in good.items():
            pol=h.policy(k)
            assert valid==[s for s in masks if all(pol[i]<=s for i in s)]
            for s in masks:
                assert h.repair(k,s)==frozenset.intersection(*(u for u in valid if s<=u))
            C.update(checked=len(masks))
        for s in masks:
            keep=h.retain([s])
            assert keep==frozenset.intersection(*(k for k,v in good.items() if s in v))
            C.update(required=1)
        offers=[(s,rng.randrange(6)) for s in rng.choices(masks,k=8)]
        costs=[rng.randrange(5) for _ in range(n)]
        def net(k):
            return sum(r for s,r in offers if s in good[k])-sum(costs[i] for i in k)
        best=max(map(net,good))
        z=h.optimize(costs,offers)
        assert z.kept==frozenset.intersection(*(k for k in good if net(k)==best))
        assert z.net==best and z.granted=={i for i,(s,_) in enumerate(offers) if s in good[z.kept]}
        C.update(histories=1,plans=len(masks),optima=1)
print(C)
