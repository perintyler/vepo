from ctrl import *
rng=Random(9501)
w=Counter()
for trialno in range(100):
    N=6
    n=6
    m=[rng.randrange(1<<n) for _ in range(N)]
    g=[[(rng.randrange(N),rng.choice([0]+[s*b.bit_length() for b in bits(mask) for s in [-1,1]])) for _ in range(rng.randrange(6))] for mask in m]
    d=Back(n)
    U,live,project=reach(d,g,[(0,z) for z in m],[1,3,4],54,w)
    for x in range(64):
        j=(x&1)|((x>>1)&6)
        for r in range(N):
            w['edges']+=sum(map(len,g))
            assert w['edges']<10000000
            assert not direct(x,r,g,m)&54&~sum(b for b,y in live.items() if y[r]>>j&1)
            w['tested']+=1
print(w)
