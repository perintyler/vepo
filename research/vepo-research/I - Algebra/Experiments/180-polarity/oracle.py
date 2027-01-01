from polarity import Common,Affine
from itertools import combinations
from random import Random
rng=Random(180)
total=0
for n in range(1,9):
    edges=list(combinations(range(n),2))
    inputs=range(1<<len(edges)) if n<=5 else (rng.getrandbits(len(edges)) for _ in range(12))
    for m in inputs:
        graph=[0]*n
        for t,(i,j) in enumerate(edges):
            if m>>t&1:graph[i]|=1<<j;graph[j]|=1<<i
        z=Common(graph)
        tags=set()
        for x in range(1<<n):
            k=z.label(x);tags.add(k)
            need=0
            for i,g in enumerate(graph):
                if x>>i&1:need|=((1<<n)-1)^g
            assert z.tests(k)==need and x&~need==0
            y=rng.randrange(1<<n)
            assert z.merge(k,z.label(y))==z.label(x|y)
        assert len(tags)==len(z.tags)
        if all((a&b).bit_count()<=1 for a,b in combinations(graph,2)):
            assert len(tags)<=2*n+2
        total+=1
print('graphs',total)
for p in (5,7,11,521,65537):
    f=Affine(p)
    print(p,f.n,f.size,(f.size-1).bit_length())
    if p<=11:
        rows=[sum(1<<j for j in range(f.n) if f.neighbor(i,j)) for i in range(f.n)]
        masks=[(1<<f.n)-1,0]+rows+[1<<i for i in range(f.n)]
        assert len(Common(rows).tags)==f.size==len(set(masks))
        for x,a in enumerate(masks):
            for y,b in enumerate(masks):assert masks[f.merge(x,y)]==a&b
    else:
        for _ in range(500):
            x,y=[rng.randrange(f.n)+2 for i in range(2)]
            z=f.merge(x,y)
            if z!=1:
                assert z>=f.n+2
                v=z-f.n-2
                assert f.missing(x,v) and f.missing(y,v)
            t=rng.randrange(f.size)
            assert f.merge(f.merge(t,x),y)==f.merge(t,z)
