from itertools import combinations,product
from functools import cache
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def width(d):
    return 1 if d==1 else 2**(d//2) if d%2==0 else 3*2**((d-3)//2)

@cache
def palette(d):
    if d==1: return {'':0}
    old=palette(d-1)
    charge(6*len(old))
    raw={'':0}
    for path,c in old.items():
        raw['0'+path]=c
        raw['1'+path]=width(d)-1-c
    lookup={}
    return {p:lookup.setdefault(raw[p],len(lookup)) for p in sorted(raw,key=len)}

def adjacent(a,b,d):
    if a.startswith(b) or b.startswith(a): return False
    if d>2 and len(a)==len(b)==1: return False
    p=next(k for k,(x,y) in enumerate(zip(a,b)) if x!=y)
    return len(a)+len(b)-p<=d

@cache
def trees(d):
    if d==1: return [('',)]
    result=[]
    for i in range(1,d):
        for a,b in product(trees(i),trees(d-i)):
            charge(d+d*(d-1)//2)
            result.append(tuple('0'+x for x in a)+tuple('1'+y for y in b))
    return result

def words(k):
    return [''.join(s) for s in product('01',repeat=k)]
for d in range(2,10):
    p=palette(d)
    k=d//2
    clique=words(k) if not d%2 else ['0'+s for s in words(k)]+['1'+s for s in words(k-1)]
    charge(len(clique)**2)
    assert len(clique)==len(set(p.values()))==width(d)
    assert all(adjacent(a,b,d) for a,b in combinations(clique,2))
    seen=set()
    for t in trees(d):
        assert len({p[x] for x in t})==d
        seen.update(combinations(t,2))
    charge(len(p)**2//2)
    edges={(a,b) for a,b in combinations(sorted(p),2) if adjacent(a,b,d)}
    assert seen==edges
    assert all(p[a]!=p[b] for a,b in edges)
    print(d,len(p)-1,len(edges),len(trees(d)),len(clique))
print('charged incl replay',2*units)
