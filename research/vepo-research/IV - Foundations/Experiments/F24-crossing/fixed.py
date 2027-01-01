from itertools import combinations,islice
from math import comb

if not __debug__: raise RuntimeError
used=142505


def tick(n=1):
    global used
    if used+n>180000:
        raise RuntimeError("cap")
    used+=n


def slots(g):
    r=0
    while comb(r,r//2)<g:
        tick()
        r+=1
    return r


def verify(g,d):
    r=slots(g)
    groups=[((1<<d)-1)<<(d*i) for i in range(g)]
    pool=(1<<(g*d))-1
    queries=[sum(1<<(d*i+j) for i in range(g)) for j in range(d)]
    keys=list(islice(combinations(range(r),r//2),g))
    queries.extend(sum(groups[i] for i in range(g) if j in keys[i]) for j in range(r))
    for lost in [0]+[group^(1<<(i*d+j)) for i,group in enumerate(groups) for j in range(d)]:
        read=0
        for q in queries:
            tick()
            if not q&lost:
                read|=q
        assert read==pool^lost
    if d+r<2*d-1:
        pairs=[]
        for i,group in enumerate(groups):
            a={j for j,q in enumerate(queries) if not q&group}
            b={j for j,q in enumerate(queries) if q&(1<<(i*d))}
            assert not a&b and len(a)+len(b)<=r+1
            for x,y in pairs:
                tick()
                assert a&y and b&x
            pairs.append((a,b))


for g in range(1,11):
    for d in range(2,9):
        verify(g,d)
for d in [4,8,16,32,64,128]:
    g=(1<<d)//d
    r=slots(g)
    print("fixed",d,max(d,min(2*d-1,d+r-1)),d+r)
print("aggregate",used)

