from collections import Counter,defaultdict
from itertools import product,combinations
from random import Random
from checkpoints import tree,line

def components(parent,frames):
    out=defaultdict(set)
    for i in range(len(parent)):
        for k in 'ab':
            j=i
            while j>=0 and k not in frames[j]:
                j=parent[j]
            if j>=0:out[j,k].add(i)
    return {ik: frozenset(c) for ik,c in out.items()}
rng=Random(143)
stats=Counter()
for n in range(6):
    sets=[set(s) for j in range(n+1) for s in combinations(range(n),j)]
    for parent in product(*(range(-1,i) for i in range(n))):
        for frames in product(['','a','b','ab'],repeat=n) if n<5 else [tuple(rng.choices(['','a','b','ab'],k=n)) for _ in range(220)]:
            cs=components(parent,frames)
            z=tree(parent,frames)
            selected=set(z.selected)
            assert len(z.selected)==len(z.witnesses)==len(selected)
            assert all(c&selected for c in cs.values())
            assert all(not cs[i]&cs[j] for i,j in combinations(z.witnesses,2))
            covers=[s for s in sets if all(c&s for c in cs.values())]
            assert len(selected)==len(covers[0])
            stats['trees']+=1
            stats['sets']+=len(sets)
            if parent==tuple(range(-1,n-1)):
                costs=rng.choices(range(1,20),k=n)
                p=line(frames,costs)
                assert set(p.selected) in covers
                assert p.cost==min(sum(costs[i] for i in s) for s in covers)
                assert set(p.kernels)=={(min(c),max(c)) for c in cs.values() if not any(x<c for x in cs.values())}
                stats['weighted']+=1
            if n<=3:
                for diff in product((0,1),repeat=len(cs)):
                    bad=set().union(*(c for c,d in zip(cs.values(),diff) if d))
                    assert bool(bad)==bool(bad&selected)
                    stats['faults']+=1
print(stats)
