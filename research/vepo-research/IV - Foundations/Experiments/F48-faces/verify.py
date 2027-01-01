from functools import cache
from collections import Counter
from itertools import combinations, product
if not __debug__:raise RuntimeError
events=Counter(reserve=9000)
def tick(key,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[key]+=n

def hull(X,x,y):
    return [z for z in X if not (z^x)&(z^y)]
@cache
def trees(X):
    tick("tree state")
    leaves={(X,)}
    for j in range(3):
        left=tuple(x for x in X if not x>>j&1)
        right=tuple(x for x in X if x>>j&1)
        if not left or not right:continue
        for a,b in product(trees(left),trees(right)):
            tick("join")
            leaves.add(tuple(sorted(a+b)))
    return leaves
for r in range(1,9):
    instances=merges=0
    for X in combinations(range(8),r):
        leaves=trees(X)
        instances+=1
        assert {len(p) for p in leaves}==set(range(1,r+1))
        for x,y in combinations(X,2):
            tick("pair")
            can={len(p) for p in leaves if any(x in c and y in c for c in p)}
            assert can==set(range(1,r-len(hull(X,x,y))+2))
            merges+=1
    print("worlds",r,instances,merges,events.total(),flush=True)

for n in range(2,5):
    edges=list(combinations(range(n),2))
    for mask in range(1<<len(edges)):
        E=[e for j,e in enumerate(edges) if mask>>j&1]
        A=n+len(E)+1
        X=[]
        witnesses=[]
        for i in range(n):
            block=((1<<A)-1)<<(n+A*i)
            full=block|(1<<i)
            X.extend(full^(1<<(n+A*i+j)) for j in range(A))
            witnesses.append(full)
        witnesses.extend((1<<i)|(1<<j) for i,j in E)
        Y=X+witnesses
        assert len(set(Y))==len(Y)
        for a,b in combinations(range(len(X)),2):
            tick("replicas")
            expected=a//A==b//A or (a//A,b//A) in E
            assert (len(hull(Y,X[a],X[b]))>2)==expected
    print("graphs",n,1<<len(edges),events.total(),flush=True)

# Explicit star menus with no equal lengths at variable sites.
for u in range(3,9):
    masks=Counter()
    for indices in combinations(range(2*u-2),u-1):
        tick("menu")
        j=sum(i<u-1 for i in indices)
        masks[1<<j]+=1
    assert len(masks)==u and all(len(hull(masks,x,y))==2 for x,y in combinations(masks,2))
    print("star",u,sorted(masks.values()))
print(events,events.total())

