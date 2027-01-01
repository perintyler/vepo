from itertools import combinations
from collections import Counter
cost=0
def tick(n):
    global cost
    assert cost+n<=1400000
    cost+=n
def families(n,a=0,F=()):
    if F:yield F
    for j in range(a,1<<n):
        tick(1)
        if all(i&j not in (i,j) for i in F):
            yield from families(n,j+1,F+(j,))
def conditions(n,F):
    tick(1<<n)
    traces={frozenset(i for i,v in enumerate(F) if x&v==x) for x in range(1<<n)}
    a=[int(any(v&x==x for v in F)) for x in range(1<<n)]
    for j in range(n):
        for x in range(1<<n):
            if not x>>j&1:a[x]-=a[x|1<<j]
    p=sum(v>0 for v in a)
    q=sum(v<0 for v in a)
    r=p+q
    c=len(traces)
    assert r!=2 and c<=min(1<<len(F),(1<<q)+p)
    k=r//2
    bound=(1<<((r-1)//2))+k+1
    assert c<=bound
    if r>=3 and c==bound:
        assert p==len(F)==k+1 and q==(r-1)//2
        neg=[frozenset(i for i,v in enumerate(F) if x&v==x) for x,s in enumerate(a) if s<0]
        assert sorted(map(len,neg))==[2]*(q-1)+[2+int(r%2==0)]
        center=next(iter(set.intersection(*map(set,neg))))
        assert set.union(*map(set,neg))==set(range(p))
        predicted={frozenset()}|{frozenset([i]) for i in range(p)}
        for mask in range(1,1<<q):
            tick(1)
            predicted.add(frozenset.union(*(e for i,e in enumerate(neg) if mask>>i&1)))
        assert predicted==traces
    return r,c,c==bound
result=Counter()
maxima=Counter()
for F in families(5):
    r,c,eq=conditions(5,F)
    maxima[r]=max(maxima[r],c)
    if eq:result[r]+=1
print('five',sorted(result.items()),sorted(maxima.items()),cost,flush=True)
for r in range(3,16):
    k=r//2
    q=(r-1)//2
    C=(1<<q)-1
    F=[C]+[(C^(1<<(i%q)))|(1<<(q+i)) for i in range(k)]
    got,c,eq=conditions(k+q,F)
    assert eq and got==r
    print(r,c,cost)
