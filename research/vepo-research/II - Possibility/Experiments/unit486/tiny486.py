from unit486 import *
rng=Random(484)
L=Work()
for it in range(60):
    I=[]
    for k in range(8):
        cubes=[]
        for j in range(rng.randint(1,3)):
            m=rng.randrange(8)
            cubes.append((m,rng.randrange(8)&m))
        I.append((rng.randint(1,15),rng.randint(0,3),rng.randint(1,2),1<<k,cubes))
    def valid(S):
        for x in range(8):
            row=Counter()
            for p,n,w,z,a in S:
                if any(x&m==y for m,y in a):row[n]=max(row[n],w)
            if sum(row.values())>2:return False
        return True
    z,S=solve(I,L)
    assert valid(S)
    t=rng.randint(0,90)
    y,R=solve(I,L,T=t)
    assert y==max(z,t) and (y==t or (valid(R) and sum(v[0] for v in R)==y))
    assert z==max(sum(r[0] for r in subset) for k in range(9) for subset in combinations(I,k) if valid(subset))
print(60,dict(L))
