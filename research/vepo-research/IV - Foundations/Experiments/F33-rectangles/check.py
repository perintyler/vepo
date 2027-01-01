"""Small independent schedule oracle and certificates for the extremal family."""
from collections import Counter
from itertools import combinations, permutations
from bundles import collect, compile_plan, fixed_plan

if not __debug__: raise RuntimeError
counts=Counter(reserve=32000)
def tick(key):
    if counts.total()>=190000: raise RuntimeError("aggregate")
    counts[key]+=1

def ids(n,m):
    return frozenset(i for i in range(n) if m>>i&1)

def fixed_check(worlds):
    calls=fixed_plan(worlds,charge=lambda:tick("fixed"))
    for live in worlds:
        tick("replay")
        assert frozenset().union(*(q for q in calls if q<=live))==live
    return len(calls)

best={}
for r in range(4):  # singletons always suffice
    for qs in combinations(range(1,8),r):
        ok=0
        for mask in range(8):
            tick("oracle")
            have=0
            for q in qs:
                if q&mask==q: have|=q
            if have==mask: ok|=1<<mask
        for family in range(1,256):
            tick("family")
            if family&ok==family:
                best.setdefault(family,r)
for family in best:
    assert fixed_check([ids(3,w) for w in sorted(ids(8,family))])==best[family]
assert len(best)==255
print("three paths by fixed optimum",sorted(Counter(best.values()).items()),counts.total(),flush=True)

for m in range(3):
    worlds=[ids(6,63)]
    if m<2: worlds.append(frozenset())
    for j in range(2):
        for k in range(2+(j<m)):
            worlds.append(ids(6,63^((7^(1<<k))<<(3*j))))
    before=counts["fixed"]
    f=fixed_check(worlds)
    policy=compile_plan(worlds,charge=lambda:tick("adaptive"))
    lengths=[]
    for live in worlds:
        used=[]
        def probe(paths):
            tick("call")
            used.append(paths)
            return {p:p+1 for p in paths} if paths<=live else None
        assert collect(policy,probe)=={p:p+1 for p in live}
        lengths.append(len(used))
    assert max(lengths)==policy.depth==3+(m>0)
    assert f==4+(m>0)
    print("m",m,"adaptive",lengths,"fixed",f,"fixed charges",counts["fixed"]-before,flush=True)

for t in range(1,8):
    # Heap addresses, success right. Keep all nonzero leaves.
    N=2**t-1
    full=set(range(1,N+1))
    certificate={}
    for leaf in range(1,N+1):
        node=1
        live=set()
        for shift in reversed(range(t)):
            if (leaf>>shift)&1:
                live.update(full if node==N else {node})
                last=node
                node=2*node+1
            else:
                node*=2
        assert last not in certificate
        certificate[last]=live
        node=1
        got=set()
        for shift in reversed(range(t)):
            tick("tree")
            q=full if node==N else {node}
            yes=q<=live
            assert yes==bool((leaf>>shift)&1)
            if yes: got.update(q)
            node=2*node+yes
        assert got==live
    for a,b in combinations(certificate,2):
        tick("pair")
        assert a not in certificate[b] or b not in certificate[a]
    assert certificate[N]==full and set(certificate)==full
    if t<=3: assert fixed_check(list(certificate.values()))==N
    print("depth",t,"pairwise incompatible",N)

# In the R10 order control, two calls must separate all damaged masks
# on the first call and any successful damaged mask must receive all its live labels.
def can_finish(q):
    tick("order")
    errors=set()
    for bad in ("dxa","dyb","xy"):
        error=next((j for j in q if j in bad),None)
        if error in errors or error is None and set(q)!=set("dxyab")-set(bad):
            return False
        errors.add(error)
    return True
canonical=[q for i in range(1,6) for q in combinations("dxyab",i) if can_finish(q)]
ordered=[q for i in range(1,6) for q in permutations("dxyab",i) if can_finish(q)]
assert not canonical and tuple("abd") in ordered
print("first queries enabling two calls",len(canonical),len(ordered))
print(counts,counts.total())

