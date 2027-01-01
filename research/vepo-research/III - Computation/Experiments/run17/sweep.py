from itertools import product
import random
rng=random.Random(17007)
def sweep(bits,items):
    end=0; bad=None
    seen=set(); tested=0
    for l,r in sorted(items):
        assert l<r
        if bad is not None and l<=bad:
            good=r<=bad
        else:
            good=True
            for i in range(max(l,end),r):
                assert i not in seen
                seen.add(i)
                if bits[i]==0:
                    good=False
                    bad=i
                    end=i+1
                    break
            if good:end=max(end,r)
        assert good==all(bits[l:r])
        tested+=1
    return tested,len(seen)
for n in range(1,10):
    checks=probes=0
    spans=[(i,j) for i in range(n) for j in range(i+1,n+1)]
    for bits in product(range(2),repeat=n):
        for batch in [spans, rng.choices(spans,k=40),rng.choices(spans,k=15)]:
            t,p=sweep(bits,batch)
            checks+=t; probes+=p
            if all(bits): assert p==len({k for i,j in batch for k in range(i,j)})
    print(n,checks,probes)

