from itertools import combinations
from collections import Counter
from safe_batch import capacity, maximum_batch
if not __debug__:raise RuntimeError
events=Counter(reserve=10000)
def tick(name,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[name]+=n
def independent(X,k,batch):
    for a,b in combinations(batch,2):
        if sum(all(c in pair for c,pair in zip(z,zip(a,b))) for z in X)<len(X)-k+2:
            return False
    return True
def solve(X,k):
    tick("solve")
    answer=maximum_batch([list(X)*2],len(X[0]),k)
    got=[a.text for a in answer]
    assert len(set(got))==len(got) and independent(X,k,got)
    assert all(len(a.choices)==1 and (list(X)*2)[a.choices[0]]==a.text for a in answer)
    return len(got)

def examine(domain):
    for m in range(1,len(domain)+1):
        for X in combinations(domain,m):
            for k in range(1,m+1):
                best=0
                for mask in range(1,1<<m):
                    tick("subset")
                    batch=[v for i,v in enumerate(X) if mask>>i&1]
                    if independent(X,k,batch):
                        best=max(best,len(batch))
                assert best==solve(X,k)<=capacity(m,k)
    print("domain",len(domain),events.total(),flush=True)
examine([bytes([(x>>j)&1 for j in range(3)]) for x in range(8)])
examine([bytes([x//2,x%2]) for x in range(6)])

for m in range(2,22):
    for k in range(2,m+1):
        b=capacity(m,k)
        t,odd=divmod(m-k+2,2)
        size=b*t+odd
        assert size<=m and (b+1)*t+odd>m
        zero=bytes(m)
        def interval(i,j):
            return bytes(i)+bytes([1])*(j-i)+bytes(m-j)
        selected=[interval(i*t,(i+1)*t) for i in range(b)]
        X=selected+([zero] if odd else [])
        X.extend(interval(i*t,i*t+j) for i in range(b) for j in range(1,t))
        X.extend(interval(j,j+1) for j in range(size,m))
        assert len(set(X))==len(X)==m
        tick("construction")
        assert independent(X,k,selected) and solve(X,k)==b
print("construct",events.total(),flush=True)

for n in (3,16,64):
    pair=maximum_batch([[b"",b""]]+[[b"0",b"0",b"1"]]*n,n,3)
    assert len(pair)==2
    print("compressed",n,2*3**n,2**n,len(pair))
print(events,events.total())

