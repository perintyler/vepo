from moments import *
from trace_product import factor_counts

words=[w for n in range(3) for w in product((0,1),repeat=n)]
rows=[[(0,2*i+1,1),(1,2*i+2,1)] if i<3 else [] for i in range(7)]
c=Counter()
for counts in product(range(3),repeat=len(words)):
    if not any(counts):
        continue
    cap=max(counts)
    S={w:v for w,v in zip(words,counts) if v}
    A=rows,{0:1},{i:v for i,v in enumerate(counts) if v}
    any_good=False
    for z in (0,1):
        R={}
        ok=True
        for n in range(4):
            for w in product((0,1),repeat=n):
                R[w]=S.get(w,0)-(R[w[:-1]] if w and w[-1]==z else 0)
                if R[w]<0:
                    ok=False
        p=numerator(A,z,cap,c)
        assert ok==(not p)
        assert evaluate(A,z,cap,2,c)==sum(v*2**i for i,v in p.items())
        assert evaluate(A,z,cap,23,c,1009)==sum(v*23**i for i,v in p.items())%1009
        c.update(tests=1,yes=int(ok))
        any_good|=ok
    assert (factor_counts(S,{0:1,1:1}) is not None)==any_good
print(c)
