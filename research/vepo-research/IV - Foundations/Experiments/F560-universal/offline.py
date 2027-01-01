from itertools import product
from page_chains import pack

def simulate(b):
    n=3*b-1
    layout=pack((n,)*b,b)
    key={v:p for p,row in enumerate(layout.pages) for v in row}
    # One representative diagonal per paired page group.
    used=set()
    count=[0]*b
    def pair(h,i):
        for s in 'AB':
            p=key[h,s,i]
            assert p not in used
            used.add(p)
        count[h]+=1
    first=set(range(layout.initial))
    selected=set()
    for h,(lo,hi) in enumerate(layout.middle):
        pair(h,lo)
        pair(h,lo+b)
        if 0<h<b-1 and h%2:
            pair(h,0)
            pair(h,n-1)
        if h==b-1 and b%2==0:
            pair(h,n-1)
        takeA=0<h<b-1 and h%2==0
        first.add(key[h,"A",hi-1] if takeA else key[h,"B",lo])
        if 0<h<b-1:
            selected.add(key[h,"B",hi] if takeA else key[h,"A",0])
    assert len(used)==len(layout.pages)
    lower=sum(x+(x+2)//3 for x in count)
    assert lower==4*b-1+(b-1)//2==len(first)+2*b+len(selected)
    def choose(h,x,y):
        A=[key[h,'A',i] for i in range(n)]
        B=[key[h,'B',i] for i in range(n)]
        p=x if x>=0 and A[x] in first else -1
        q=y if y<n and B[y] in first else n
        if p>=q:return None
        freeA={i for i in range(n) if A[i] not in first and i<q}
        freeB={i for i in range(n) if B[i] not in first and i>p}
        needed={v for i,v in enumerate(A) if i>=min({q}|freeB)}
        needed.update(v for i,v in enumerate(B) if i<=max({p}|freeA))
        needed-=first
        assert len(needed-selected)<=2
        seen=needed|first
        if x>=y:assert A[x] in seen and B[y] in seen
        else:assert max([x]+[i for i,v in enumerate(A) if v not in seen])<min(
            [y]+[i for i,v in enumerate(B) if v not in seen])
        return needed
    for h,x,y in product(range(b),range(-1,n),range(n+1)):choose(h,x,y)
    return first,choose,lower
units=12*sum(b*(3*b)**2 for b in range(2,11))+729*3*48
assert units<=750000
for b in range(2,11):
    first,choose,lower=simulate(b)
    print(b,lower)
    if b==3:
        from collections import Counter
        hist=Counter()
        for tape in product(range(3),repeat=6):
            asks=[choose(h,(1,4,7)[tape[h]],(0,2,5)[tape[h+3]]) for h in range(3)]
            hist[len(first) if None in asks else len(first.union(*asks))]+=1
        print(sorted(hist.items()),sum(k*v for k,v in hist.items()),sum(hist.values()))
print('units',units)
