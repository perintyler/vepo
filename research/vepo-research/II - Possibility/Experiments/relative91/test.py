from relative import *
rng=Random(9101)
cases=0
for n in range(1,8):
    for _ in range(30):
        N=rng.randrange(2,10)
        m=[rng.randrange(1<<n) for _ in range(N)]
        g=[[(rng.randrange(N),rng.choice([0]+[s*b.bit_length() for b in bits(mask) for s in [-1,1]])) for _ in range(rng.randrange(5))] for mask in m]
        d=Relative(n)
        r=rng.randrange(N)
        E=d.relative(r,g,m,d.reach(r,g,m))
        truth=[0]*N
        for x in range(1<<n):
            a=direct(x,r,g,m)
            for b in range(N):truth[b]|=direct(x,b,g,m)&~a;cases+=1
        assert truth==E
print('exhaustive',cases)
m=[1,1,2]
g=[[(2,1)],[(2,1)],[]]
d=Relative(2)
assert d.relative(0,g,m,d.reach(0,g,m))==[0,0,2]
