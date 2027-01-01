"""Independent full receipt history, fixed cover, and query-order controls."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations
from bundles import collect, compile_plan

if not __debug__: raise RuntimeError
counts=Counter(reserve=18000)
def tick(key):
    if counts.total()>=180000: raise RuntimeError("aggregate")
    counts[key]+=1

def ids(n,m):
    return frozenset(i for i in range(n) if m>>i&1)

@cache
def raw(n,worlds,have=0):
    tick("state")
    if len(worlds)==1 and worlds[0]==have:
        return 0
    best=n+1
    for mask in range(1,1<<n):
        tick("probe")
        yes=tuple(w for w in worlds if w&mask==mask)
        no=tuple(w for w in worlds if w&mask!=mask)
        if not yes or not no and mask&~have==0:
            continue
        cost=1+max(raw(n,yes,have|mask),raw(n,no,have) if no else 0)
        best=min(best,cost)
    return best

def compare(n,worlds):
    worlds=tuple(sorted(worlds))
    f=[ids(n,w) for w in worlds]
    p=compile_plan(f,charge=lambda:tick("compiler"))
    assert p.depth==raw(n,worlds)
    lengths=[]
    for v in f:
        def probe(paths):
            tick("replay")
            assert paths
            calls.append(paths)
            return {j:2*j for j in paths} if paths<=v else None
        calls=[]
        assert collect(p,probe)=={j:2*j for j in v}
        lengths.append(len(calls))
    assert max(lengths)==p.depth
    return p.depth

def fixed(n,ws):
    need=sum(w<<(n*j) for j,w in enumerate(ws))
    rows=[]
    for q in range(1,1<<n):
        tick("fixed")
        rows.append(sum(q<<(n*j) for j,w in enumerate(ws) if w&q==q))
    @cache
    def opt(rem):
        tick("cover")
        if not rem: return 0
        choices=[]
        for q in rows:
            tick("option")
            if q&(rem&-rem):
                choices.append(rem&~q)
        return 1+min(map(opt,choices))
    return opt(need)

hist=Counter()
for nsets in range(1,9):
    for ws in combinations(range(8),nsets):
        hist[compare(3,ws)]+=1
print("all nonempty families on three paths",sorted(hist.items()),counts.total(),flush=True)

for g in (1,2):
    n=3*g
    for m in range(g+1):
        all_live=(1<<n)-1
        ws=[all_live]
        if m<g: ws.append(0)
        for j in range(g):
            for k in range(2+(j<m)):
                ws.append(all_live^((7^(1<<k))<<(3*j)))
        a=compare(n,ws)
        f=fixed(n,ws)
        print(g,m,ws,a,f,counts.total(),flush=True)
        assert a==1+(2*g+m-1).bit_length()
        if g==2: assert f==4+(m>0)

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

