from itertools import permutations, combinations_with_replacement
from onlinevotes import Batcher
cases=events=0
for n,k in ((1,3),(2,3),(3,3),(4,2)):
    rows=[(c,d) for d in range(1,1<<n) for c in range(1,d+1) if not c&~d]
    for seq in permutations(range(n)):
        def end(m):
            return max(i for i,j in enumerate(seq) if m>>j&1)
        for group in combinations_with_replacement(rows,k):
            windows=[(2<<end(d))-(1<<end(c)) for c,d in group]
            optimum=min(m.bit_count() for m in range(1<<n) if all(m&w for w in windows))
            a=Batcher((0,j,c,d) for j,(c,d) in enumerate(group))
            x=price=0
            for v in seq:
                x|=1<<v
                price+=len(a.step(v))
                for j,(c,d) in enumerate(group):
                    assert (d&~x!=0 if a.labels[0]>>j&1 else c&~x==0)
            assert price==optimum
            events+=n
            cases+=1
print(cases,events)
n=10
a,b=2*n,2*n+1
rows=[(0,i,1<<i,(1<<i)|(1<<(i+n))) for i in range(n)]+[(0,i,1<<i,1<<i) for i in (a,b)]
outputs=set()
for s in range(1<<n):
    pref=sorted(range(n),key=lambda i: not (s>>i&1))
    pref.insert(s.bit_count(),a)
    result=0
    for j in range(n):
        z=Batcher(rows)
        assert sum(len(z.step(i)) for i in pref)==1
        result|=len(z.step(j+n))<<j
        events+=len(pref)+1
    assert result==((1<<n)-1)^s
    outputs.add(result)
print(len(outputs),events)
