from itertools import product
from random import Random
from persistent import optimize
rng=Random(183)
tested=instances=merges=0
for blocks in [(1,),(3,),(1,2),(7,),(3,4),(3,12),(3,4,8),(15,)]:
    n=sum(blocks).bit_length();V=(1<<n)-1
    gs=[next(g for g in blocks if g>>i&1) for i in range(n)]
    weights=[rng.randrange(1,100) for _ in range(n)]
    best=[-1]*(2**n+1)
    cuts=[(a,w) for a in range(V+1) for w in range(V+1) if all(not w>>i&1 or not g&~a for i,g in enumerate(gs))]
    for keep in range(V+1):
        gain=sum(weights[i] for i in range(n) if keep>>i&1)
        choices=[[r for r in range(V+1) if not r&~g and r>>i&1 and not (keep&g&~r)] for i,g in enumerate(gs)]
        for rows in product(*choices):
            labels={0}
            for row in [1<<i for i in range(n) if keep>>i&1]+list(rows):
                labels|={x|row for x in labels}
            best[len(labels)]=max(best[len(labels)],gain)
            tested+=1
    for k in range(1<<len(blocks),2**n+1):
        z=optimize(blocks,weights,k)
        assert z.gain==max(best[:k+1])
        assert len({z.label(*x) for x in cuts})==z.size<=k
        instances+=1
        for a,w in cuts:
            tag=z.label(a,w)
            assert w&~z.bypass(tag)==z.bypass(tag)&~a==0
            for b,v in cuts:
                y=z.label(b,v)
                assert z.merge(tag,y)==z.label(a|b,w|v)
                assert z.bypass(z.merge(tag,y))==z.bypass(tag)|z.bypass(y)
                merges+=1
print(tested,instances,merges)
