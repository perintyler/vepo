from fallback167 import *
from itertools import product
def brute():
    rng=Random(16702)
    checks=options=0
    for trial in range(64):
        n=1+trial%6
        U=(1<<n)-1
        terms=[(rng.randrange(0,10),rng.randrange(U+1),rng.randrange(U+1)) for _ in range(1+trial%5)]
        P=polynomial(n,terms)
        actual=[0]*(n+1)
        for m in range(U+1):
            best=10**6
            for choice in product([0,1,2],repeat=len(terms)):
                options+=1
                if any((a,b,0)[i]&m for i,(c,a,b) in zip(choice,terms)):continue
                best=min(best,sum(c for i,(c,a,b) in zip(choice,terms) if i==2))
            assert best==cost(m,terms)
            actual[m.bit_count()]+=best
            checks+=1
        assert actual==P
    print(checks,options)
if __name__=='__main__':brute()
