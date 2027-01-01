from itertools import combinations,product
from guards import prefixes
from test_shape import check,A,B
from shape import minimum
from collections import Counter

def subsets(s):
    for k in range(len(s)+1):
        yield from map(set, combinations(s,k))
def incomparable(t):
    return all(not t.intersection(prefixes(p)) for p in t)
def vacant(e,t):
    return not (e & t) and incomparable(e|t)
core=[b'a',b'a/b',b'a/c',b'd']
# Fresh lazy alternatives. Two identities on the core. Three extra leaves.
names=core+[b'a/b/x',b'a/y',b'z']
worlds=[dict(zip(sorted(t),vs)) for t in subsets(names) if incomparable(t)
        for vs in product([A,B],repeat=len(t))]
def code(t):
    return [t.get(p) for p in names]+[sum(not p or p==q or q.startswith(p+b'/') for q in t) for p in [b'']+names]
def bitset(t):
    return sum(1<<i for i,v in enumerate(t) if v)
codes=list(map(code,worlds))
results=Counter()
for t in subsets(core):
    if not incomparable(t):continue
    tree={p:A for p in t}
    x=code(tree)
    probes=[bitset(y[i]!=v for y in codes) for i,v in enumerate(x)]
    for e in subsets(core):
        if not vacant(e,t):continue
        for r in subsets(sorted(t)):
            ins={p:A for p in r}
            z=minimum(ins,e,tree)
            assert check(z,ins,e,tree)
            k=z.size(ins)
            answers=[vacant(e,set(w)) and ins.items()<=w.items() for w in worlds]
            bad=bitset(not a for a in answers)
            for w,ok in zip(worlds,answers):
                a=check(z,ins,e,w)
                assert not a or ok,(z,ins,e,w)
                results['tests']+=1
                results['yes']+=a
                results['miss']+=ok and not a
            for j in range(k):
                for ind in combinations(range(len(probes)),j):
                    results['smaller']+=1
                    remain=bad
                    for i in ind:remain &= ~probes[i]
                    assert remain,(t,e,r,z,ind)
            results['certificates']+=1
print(len(worlds),results)
