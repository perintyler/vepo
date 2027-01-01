from itertools import product,combinations
from preflight import Preflight
def sub(m):
    x=m
    while True:
        yield x
        if not x:break
        x=(x-1)&m
count=0
for blocks in [(1,),(3,),(1,2),(7,),(3,4),(3,12),(3,4,8),(15,)]:
    V=sum(blocks);n=V.bit_length()
    # Generate separating principal tests in a meet-closed system of ideals.
    def ideals():
        for w in sub(V):
            needs=sum(g for g in blocks if w&g)
            for more in sub(V^needs):yield (w<<n)|needs|more
    allcuts=list(ideals())
    top=max(allcuts)
    def measures(i):
        g=next(g for g in blocks if g>>i&1)
        # Largest cut missing test i. The separator contains it and omits write i.
        j=(V^(1<<i))|((V^g)<<n)
        return [x for x in allcuts if x&j==j and not (x>>(i+n)&1)
                ]
    # Independently require pure-test vs pure-test-minus-i separation.
    opts=[measures(i) for i in range(n)]
    def calc(seq):
        closed={top}
        for x in seq:closed|={c&x for c in closed}
        return len(closed)
    for t in range(n+1):
        z=Preflight(blocks,t)
        labels=set()
        for x in allcuts:
            a,w=x&V,x>>n
            tag=z.label(a,w)
            labels.add(tag)
            assert w & ~z.bypass(tag)==z.bypass(tag)&~a==0
            for y in allcuts:
                assert z.merge(tag,z.label(y&V,y>>n))==z.label((x|y)&V,(x|y)>>n)
        assert len(labels)==z.size and z.bypass(z.label(V,0)).bit_count()>=t
        best=1<<30
        patterns=set()
        for tests in combinations(range(n),t):
            pattern=tuple(sum(g>>i&1 for i in tests) for g in blocks)
            if pattern in patterns:continue
            patterns.add(pattern)
            extra=[[x for x in allcuts if x&V==V^(1<<i)] for i in tests]
            for seq in product(*opts,*extra):
                count+=1
                assert count<=200000
                best=min(best,calc(seq))
        assert best==z.size,(blocks,t,best,z.size)
    print(blocks,count)
