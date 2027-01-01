from itertools import combinations,product
from random import Random
from collections import Counter
from leaders import design
rng=Random(184)
seen=Counter();trials=0
for n in range(1,6):
    pairs=list(combinations(range(n),2))
    for m in range(1<<len(pairs)):
        edges=[e for i,e in enumerate(pairs) if m>>i&1]
        g=[0]*n
        for i,j in edges:
            g[i]|=1<<j;g[j]|=1<<i
        a=max((s for s in range(1,1<<n) if all(s&~g[i]==1<<i for i in range(n) if s>>i&1)),key=int.bit_count)
        w=[rng.randint(1,7) for _ in range(n)]
        h=a.bit_count();A=[i for i in range(n) if a>>i&1];B=[i for i in range(n) if i not in A]
        opt=base=10**9
        for colors in product(range(h),repeat=len(B)):
            trials+=1
            c={v:k for k,v in enumerate(A)}|dict(zip(B,colors))
            blocks=[[w[i] for i in range(n) if c[i]==k] for k in range(h)]
            if max(map(len,blocks))-min(map(len,blocks))>1:continue
            cost=sum(len(b)*min(b) for b in blocks)
            base=min(base,cost)
            if all(c[i]!=c[j] for i,j in edges):opt=min(opt,cost)
        z=design(g,a,w)
        assert z.unconstrained<=z.lower<=opt
        if z.blocks:
            assert z.lower==opt==sum(b.bit_count()*min(w[i] for i in range(n) if b>>i&1) for b in z.blocks.groups)
        if z.lower>z.unconstrained and not seen['strict']:print('strict',g,a,w,z)
        seen['strict']+=z.lower>z.unconstrained
        seen['certified' if z.blocks else ('feasible' if opt<10**9 else 'impossible')]+=1
print(trials,sorted(seen.items()))
