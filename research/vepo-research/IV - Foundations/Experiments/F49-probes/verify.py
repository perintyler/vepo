from collections import Counter
from itertools import product, combinations
from random import Random
from safe_pair import safe_pair
if not __debug__:raise RuntimeError
event=Counter(reserve=12000)
def tick(key,n=1):
    if event.total()+n>190000:raise RuntimeError(event)
    event[key]+=n

examples={}
def oracle(sites,length,masks=None):
    tick("case")
    X=set()
    for words in product(*sites):
        tick("vector")
        s=b"".join(words)
        if len(s)==length and (masks is None or all(c in m for c,m in zip(s,masks))):X.add(s)
    for k in range(1,len(X)+2):
        tick("oracle")
        if k>len(X):
            try:safe_pair(sites,length,k,masks=masks)
            except ValueError:continue
            raise AssertionError("missing infeasible")
        pairs={}
        for x,y in combinations(sorted(X),2):
            tick("pair")
            if sum(any(z[i] not in (x[i],y[i]) for i in range(length)) for z in X)<=k-2:
                pairs[(x,y)]=sum(any(sum(v[i]==u[i] for v in X)<k-1 for i in range(length)) for u in (x,y))
        got=safe_pair(sites,length,k,masks=masks)
        assert bool(got)==bool(pairs),(sites,length,k,masks,got,pairs)
        if got:
            for p in got:
                assert len(p.choices)==len(sites)
                assert all(0<=j<len(menu) for menu,j in zip(sites,p.choices))
                assert b"".join(menu[j] for menu,j in zip(sites,p.choices))==p.text
            a,b=sorted(p.text for p in got)
            assert (a,b) in pairs
            if len(set(pairs.values()))==1 and 2<k<len(X):
                examples.setdefault(pairs[a,b],(sorted(X),k,(a,b)))

for N in (2,3):
    for subset in range(1,1<<(N*N)):
        oracle([[bytes((48+i//N,48+i%N)) for i in range(N*N) if subset>>i&1]],2)
    print(N,examples,event.total(),flush=True)
catalog=[(b"",b"a"),(b"b",b"ac"),(b"",b""),(b"a",b"b",b"b"),(b"ab",b"b",b"a")]
for sites in product(catalog,repeat=3):
    for L in range(6):oracle(sites,L)
print("menus",event.total(),flush=True)
r=Random(49)
for _ in range(450):
    L=r.randrange(7)
    sites=[r.choice(catalog) for __ in range(r.randrange(1,5))]
    masks=[r.choice((b"abc",b"ac",b"ab",b"c",b"b")) for _ in range(L)]
    oracle(sites,L,masks)
print("masked",event.total(),flush=True)
for n in (3,6,10):
    star=[(b"0",b"00")]*(n-1)+[(b"1",)]+[(b"0",b"00")]*(n-1)
    for k in (2,n-1,n):
        tick("star")
        assert bool(safe_pair(star,3*n-2,k))==(k==n)
for n in (8,64):
    sites=[(b"",b""),(b"0",b"1",b"1")]*n+[(b"",)]
    pair=safe_pair(sites,n,3)
    assert pair and all(a!=b for a,b in zip(*[p.text for p in pair]))
    print("regular",n,6**n,2**n)
print(event,event.total())

