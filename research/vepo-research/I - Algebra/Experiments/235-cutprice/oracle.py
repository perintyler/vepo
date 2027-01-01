from cutprice import Meter,optimize
from consider import insert,generators
from itertools import permutations,product,combinations
from progress import _bits
from random import Random
cases=words=steps=calls=discarded=0
def test(d,t):
    global cases,words,steps,calls,discarded
    cases+=1
    n=len(d)
    m=Meter(d,t)
    opts={}
    for seq in permutations(range(n)):
        if any(seq.index(i)>seq.index(j) for j in seq for i in _bits(d[j])):continue
        words+=1
        q=insert(d,[(i,j) for i,j in combinations(seq,2) if t[i]==t[j]])
        price=prefix=ports=0
        rows=m.empty
        for j in seq:
            ports,rows,p=m.advance(prefix,ports,rows,j)
            steps+=1
            assert steps<=1000000
            assert p==sum(v==j and t[i]!=t[v] for i,v in generators(q))
            price+=p
            prefix|=1<<j
        opts[seq]=price
    for b in sorted({1,2,n}):
        sol=optimize(d,t,range(n),block=b)
        calls+=sol.moves
        discarded+=sol.discarded
        assert opts[sol.order]==sol.price==min(v for s,v in opts.items() if all(i//b==j//b for i,j in enumerate(s)))
for n in range(1,5):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        for t in product(range(n),repeat=n):
            if any(v>1+max(t[:j],default=-1) for j,v in enumerate(t)):continue
            test(d,t)
    print(n,cases,words,steps,calls,discarded,flush=True)
rng=Random(235)
for n in (5,6,7):
    for _ in range(25):
        d=insert(tuple(1<<j for j in range(n)),[e for e in combinations(range(n),2) if rng.random()<.3])
        test(d,[rng.randrange(3) for j in range(n)])
    print(n,cases,words,steps,calls,discarded,flush=True)
