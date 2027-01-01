from parity import vector,parts,reduce_costs,Stats,solve
from evidence import partition,join,full
from flags import solve as original
from consortium import check
from collections import Counter
from itertools import combinations
from random import Random
stats=Counter()
rng=Random(149)
for k in range(2,6):
    p=[partition(k,((i,m.index(x)) for i,x in enumerate(m))) for m in parts(k,k)]
    for flags in [[(a,) for a in p],[(a,b) for a in p for b in p if join(a,b)==a]]:
        table={f:(rng.randint(0,999),None) for f in flags}
        kept=reduce_costs(table,Stats())
        for g in flags:
            opt=[]
            opt2=[]
            for f in flags:
                a=all(full(join(x,y)) for x,y in zip(f,reversed(g)))
                assert a==(vector(f)&vector(g,True)).bit_count()%2
                if a:
                    opt.append(table[f][0])
                    if f in kept:opt2.append(table[f][0])
                stats['products']+=1
            assert min(opt)==min(opt2)
        print(k,len(flags[0]),len(flags),len(kept))
for _ in range(370):
    k=rng.randrange(2,5)
    n=rng.randrange(1,12)
    frames=rng.choices(['a','b','c','ab',''],k=n)
    offers=[[(u,v,rng.randrange(16)) for u,v in combinations(range(k),2) if rng.random()<.8] for _ in frames]
    z=solve(k,frames,offers)
    orig=original(k,frames,offers)
    assert (orig is None)==(z is None)
    if z:
        assert check(k,frames,z[1]) is None and z[0]==orig.cost
        stats['attempts']+=z[2].attempts
        stats['eliminated']+=z[2].eliminated
    stats['models']+=1
print(stats)
