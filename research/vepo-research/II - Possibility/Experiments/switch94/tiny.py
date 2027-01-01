from trim import *
rng=Random(9401)
cases=visits=0
for k in range(2,9):
    for trial in range(30):
        n=6
        m=[rng.randrange(1<<n) for i in range(k)]
        g=[[(rng.randrange(k),rng.choice([0]+[s*b.bit_length() for b in bits(mask) for s in [-1,1]])) for _ in range(rng.randrange(6))] for mask in m]
        d=Back(n)
        seed=d.mk(1,1,0)
        col=backward(d,g,m,1,seed)
        visits+=d.visits
        for x in range(1<<n):
            # Charge full graph per root even if reach stops early.
            visits+=sum(map(len,g))*k
            assert visits<8000000
            for i in range(k):
                seen=direct(x,i,g,m)
                if seen&1 and not x&1:assert d.value(x,[col[i]])==1
                if not seen&1:assert seen==direct(x|1,i,g,m)
                cases+=1
            visits+=sum(map(len,g))*k
            assert visits<8000000
print(cases,visits)
