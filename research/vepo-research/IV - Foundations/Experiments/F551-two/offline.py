from itertools import product
def ceil(a,b):return (a+b-1)//b
def formula(n,b,r):
    M=ceil(n,b)
    return M+ceil(ceil(2*n,b)-M,2*r-1)
def solve(n,b,r):
    M=ceil(n,b)
    P=ceil(2*n,b)
    g=P-M
    core=M-g
    step=ceil(g,2*r-1)
    lens=[min(b,n-j*b) for j in range(g)]
    groups=[]
    pages=[]
    pivot=g//2
    start=0
    initial=[]
    for j in range(g+1):
        if core and j==pivot:
            mid=range(start,start+n-g*b)
            initial.append(len(pages))
            pages.append(tuple(mid)+tuple(i+n for i in mid))
            start+=len(mid)
        if j<g:
            groups.append((len(pages),len(pages)+1))
            pages.extend(tuple(range(start+h*n,start+h*n+lens[j])) for h in range(2))
            start+=lens[j]
    assert start==n and len(pages)==P and max(map(len,pages))<=b
    assert sorted(i for p in pages for i in p)==list(range(2*n))
    def work(x,y):
        # singleton extrema, x=-1 or y=n for absence
        seen=set()
        A=B=False
        rounds=0
        def buy(batch):
            nonlocal A,B,rounds
            if batch:
                rounds+=1
                for p in batch:
                    assert p not in seen
                    seen.add(p)
                    A|=x in pages[p]
                    B|=n+y in pages[p]
        lo,hi=0,g
        pending=initial.copy()
        while hi-lo>step:
            k=min(step,(hi-lo)//2)
            aa=[i for i,j in groups[hi-k:hi]]
            bb=[j for i,j in groups[lo:lo+k]]
            buy(pending+aa+bb)
            pending=[]
            high=any(x in pages[p] for p in aa)
            low=any(n+y in pages[p] for p in bb)
            if high or low:
                if high and not low:buy([j for i,j in groups[lo+k:hi]])
                if low and not high:buy([i for i,j in groups[lo:hi-k]])
                break
            lo+=k
            hi-=k
        else:buy(pending+[p for pair in groups[lo:hi] for p in pair])
        known={i for p in seen for i in pages[p]}
        assert rounds<=r and (A and B and x>=y)==(x>=y)
        if x<y:
            ma=max([-1]+[i for i in range(n) if i==x or i not in known])
            mb=min([n]+[i for i in range(n) if i==y or n+i not in known])
            assert ma<mb
        return len(seen)
    return max(work(x,y) for x in range(-1,n) for y in range(n+1))
def layouts(U):
    if not U:
        yield ()
        return
    for j in U[1:]:
        yield from (((U[0],j),)+q for q in layouts(tuple(i for i in U[1:] if i!=j)))
def two(pages):
    masks=[(1<<i)|(1<<j) for i,j in pages]
    def costs(first):
        query=sum(p for i,p in enumerate(masks) if first>>i&1)
        unknown=255^query
        marks=query
        while True:
            a=marks&15
            b=marks>>4
            if not b or a.bit_length()<(b&-b).bit_length():
                force=((1<<a.bit_length())-1)<<4
                if b:force|=16-(b&-b)
                free=unknown&~force
                x,y=free&15,free>>4
                demand=force|(x&-(y&-y))|((y&((1<<x.bit_length())-1))<<4)
                yield sum(bool(row&(query|demand)) for row in masks)
            else:yield first.bit_count()
            if not marks:break
            marks=(marks-1)&query
    return min(max(costs(f)) for f in range(16))
fixtures=list(product(range(1,16),range(1,6),range(1,5)))
units=105*5**4*6+sum(8*(n+1)**2 for n,b,r in fixtures)
assert units<750000
for n,b,r in fixtures:
    assert solve(n,b,r)==formula(n,b,r),(n,b,r)
print("fixtures",len(fixtures))
for n,b in ((4,2),(5,2),(8,3),(11,3),(14,3),(15,4)):
    print(n,b,[formula(n,b,r) for r in range(1,5)])
vals=[two(p) for p in layouts(tuple(range(8)))]
assert min(vals)==formula(4,2,2)
print("full pairs",sorted((i,vals.count(i)) for i in set(vals)))
print("units",units)
