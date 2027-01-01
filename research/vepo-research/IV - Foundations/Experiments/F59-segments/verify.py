from collections import Counter
from itertools import product
from random import Random
from segments import Segments
from frontier import Trace

rng = Random(59)
catalog = [(b"a",b"aa"),(b"",b"b"),(b"a",b"a"),(b"ab",b"b"),(b"",),(b"b",b"a")]
stats = Counter()
for _ in range(120):
    sites = [rng.choice(catalog) for i in range(rng.randrange(4))]
    n = rng.randrange(5)
    s = len(sites)
    limit = rng.choice((1,2,3,4,8))
    raw = [pieces for pieces in product(*sites) if sum(map(len,pieces))==n]
    if not raw:
        stats["empty"] += 1
    candidates = {}
    totals = {}
    for code in range(1<<max(0,s-1)):
        cuts = tuple(i for i in range(1,s) if code>>(i-1)&1)
        edges = (0,)+cuts+(s,)
        tuples = {tuple(b"".join(p[a:b]) for a,b in zip(edges,edges[1:])) for p in raw}
        mass = Counter(map(b"".join,tuples))
        coords = {tuple(sum(map(len,p[:a])) for a in cuts) for p in raw}
        totals[code] = len(tuples)
        try:
            plan = Segments(sites,n,limit,cuts=cuts)
        except OverflowError:
            stats["over"] += 1
            continue
        stats["fit"] += 1
        assert plan.paths==len(tuples) and plan.offset_paths==len(coords)
        if raw:
            proxy = 1
            for a in cuts:
                proxy *= len({sum(map(len,p[:a])) for p in raw})
            assert plan.width_product==proxy>=plan.offset_paths>=max(mass.values())
        candidates[(plan.width_product,len(cuts),cuts)] = plan.paths
        assert all(plan.multiplicity(t)==v for t,v in mass.items())
        assert not plan.multiplicity(b"z"*(n+1))
        assert Counter(plan._sample((),lambda k:rank).text for rank in range(plan.paths))==mass
        def observe(probes):
            for p in probes:
                assert b"".join(m[j] for m,j in zip(sites,p.choices))==p.text
                assert len(p.choices)==len(sites)
                yield Trace(tuple((i,1<<97,b==97) for i,b in enumerate(p.text)),p.text)
        labels = [x.trace.label for wave in plan.waves(observe,rng.randrange) for x in wave]
        assert len(labels)==len(mass) and set(labels)==set(mass)
        stats["paths"] += len(tuples)
        stats["calls"] += len(labels)
    assert all(totals[i]<=totals[j] for i in totals for j in totals if i&j==i)
    try:
        best = Segments(sites,n,limit)
    except OverflowError:
        assert not candidates
    else:
        key = min(candidates)
        assert (best.width_product,len(best.cuts),best.cuts)==key
        assert best.paths==candidates[key]
print(stats,flush=True)
for n in range(2,9):
    sites = ([(b"",b"0",b"1")]*(n-1)+[(b"1",)]+[(b"0",b"1")]*(n-1)
             +[(b"#",)]+[(b"",b"a")]*(n-1))
    plan = Segments(sites,2*n,n+1,cuts=(n-1,2*n-1))
    assert plan.paths==(2**n-1)*2**(n-1)
    assert plan.width_product==n*n and plan.offset_paths==n
    for i in range(1,n+1):
        a = b"0"*(i-1)
        b = b"0"*(n-1)+b"#"+b"a"*(n-i)
        assert plan.multiplicity(a+b"1"+b)==1
        assert plan.multiplicity(a+b"0"+b)==0
    try:
        Segments(sites,2*n,2**n-1,cuts=())
    except OverflowError:
        pass
    else:
        raise AssertionError(n)
    print(n,len(plan._graph.out),plan.paths,plan.width_product,plan.offset_paths)
for k in range(1,11):
    sites = [(b"",b"a")]+[(b"a",)]*(k-1)+[(b"",b"a")]
    p = Segments(sites,k,2,cuts=range(1,k+1))
    assert p.paths==p.offset_paths==p.multiplicity(b"a"*k)==2 and p.width_product==2**k
print('gap',k,p.width_product,p.paths)
