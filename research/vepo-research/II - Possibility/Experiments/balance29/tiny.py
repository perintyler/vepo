from indexer import Index
from random import Random
rng=Random(2901)
subsets=points=0
for i in range(100):
    n=4 if i<24 else rng.randrange(13)
    g=[rng.randrange(-4,5) for _ in range(n)]
    w=list(map(abs,g))
    flips=sum(1<<j for j,x in enumerate(g) if x<0)
    low=rng.randrange(-1,sum(w)+2)
    t=low+sum(min(v,0) for v in g)
    score=lambda x:sum(v for j,v in enumerate(g) if x>>j&1)
    full=(1<<n)-1
    valid={x for x in range(1<<n) if score(x)>=t}
    points+=1<<n
    both={x for x in valid if full^x in valid}
    ix=Index(w,low)
    assert ix.count==len(both)
    for j in range(ix.count):
        z=ix.decode(j)
        assert ix.encode(z)==j and ix.decode(ix.count-1-j)==full^z
        assert z^flips in both
    if i<24:
        acceptable=sum(1<<x for x in valid)
        band=sum(1<<x for x in both)
        sides=[sum(1<<x for x in range(16) if x>>j&1) for j in range(n)]
        for s in range(1<<16):
            subsets+=1
            if s&~acceptable: continue
            if all(2*(s&a).bit_count()==s.bit_count() for a in sides):
                assert s==band or s.bit_count()<len(both)
valid={x for x in range(8) if x.bit_count()>=1 and (x&1)-(x>>1).bit_count()>=-1}
assert valid==set(range(8))-{0,6}
best=[]
for s in range(256):
    a={x for x in range(8) if s>>x&1}
    if a<=valid and all(2*sum(x>>i&1 for x in a)==len(a) for i in range(3)):
        best.append(a)
assert max(map(len,best))==4 and {1,2,4,7} in best and {2,3,4,5} in best
print(subsets,points,'control',len(best))
