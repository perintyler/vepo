from price171 import *
rng=Random(17101)
count=tests=0
for trial in range(30):
    n=2+trial%5
    R=equiv([(rng.randint(1,11),rng.randrange(1<<n),rng.randrange(1<<n)) for _ in range(3)])
    B,F,H=table(n,R,Work())
    expect=[0]*len(F)
    for q in permutations(bits((1<<n)-1)):
        count+=1
        cost=actual(n,R,q)
        for m in range(1,len(F)):
            tests+=1
            expect[m]=max(expect[m],min(cost[j.bit_length()-1] for j in bits(m)))
    assert expect[1:]==[v for v,q in F[1:]]
print(count,tests)
for t,n,p,rows in graphs():
    R=equiv(rows)
    B,F,H=table(n,R,Work())
    witnesses={q:actual(n,R,q) for v,q in set(F)}
    for m,(v,q) in enumerate(F[1:],1):
        assert min(witnesses[q][j.bit_length()-1] for j in bits(m))==v
    print(t,len(witnesses),sum(x<y for (x,z),y in zip(F[1:],H[1:])))
