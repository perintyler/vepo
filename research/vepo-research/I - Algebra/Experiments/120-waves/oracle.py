from itertools import product,permutations,combinations
from collections import Counter
from undo import History
from waves import schedule
C=Counter()
for n in range(5):
    pairs=list(combinations(range(n),2))
    masks=[frozenset(i for i in range(n) if j>>i&1) for j in range(1<<n)]
    for bits in range(1<<len(pairs)):
        edges=[e for j,e in enumerate(pairs) if bits>>j&1]
        h=History(n,edges+edges[::2]+[(i,None) for i in range(n)]+[(None,i) for i in range(n)])
        val={m:set(h.visible(m)) for m in masks}
        for start,target in product(masks,repeat=2):
            p=schedule(h,start,target)
            covers=set(p.covers())
            actual={}
            for seq in permutations(start^target):
                old=start
                out=0
                for i in seq:
                    new=old^{i}
                    out+=len(val[new]^val[old]);old=new
                actual[seq]=out
            essential=set(covers)
            for seq,out in actual.items():
                broken={(a,b) for a,b in covers if seq.index(a)>seq.index(b)}
                assert (out==p.minimum)==(not broken)
                if len(broken)==1:essential-=broken
            assert not essential
            assert p.minimum==min(actual.values())==len(val[start]^val[target])
            assert p.worst(p.layers)==p.minimum and p.worst(p.bounded(1))==max(actual.values())
            best=10**9
            for flags in product(range(2),repeat=len(p.order)):
                f=dict(zip(p.order,flags))
                waves=tuple(tuple(i for i in p.order if f[i]==b) for b in (0,1))
                upper=max(c for seq,c in actual.items() if list(map(f.get,seq))==sorted(map(f.get,seq)))
                assert upper==p.worst(waves)
                best=min(best,upper)
            assert best==p.worst(p.bounded(2))
            C.update(cases=1,schedules=len(actual),assignments=1<<len(p.order),two_loss=best>p.minimum)
print(C)
