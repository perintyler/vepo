from react485 import *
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
    assert z==max(sum(r[0] for r in subset) for k in range(9) for subset in combinations(I,k) if valid(subset))
print(60,dict(L))
from types import SimpleNamespace
for it in range(60):
    F={}
    S={}
    for n in range(4):
        s=rng.randint(1,7)
        W=[rng.randint(1,9) for _ in range(3)]
        M=SimpleNamespace(n=3,optional=s,prices=W,roots=[[(s,{x:rng.randint(0,3) for x in subsets(s)})] for i in range(3)])
        F[n]=(W,*events(M,2,set(),L,True))
        S[n]=7
    for n,(W,Q,E) in F.items():
        v=response(F,S,n,L)
        assert cost(W,v)==min(cost(W,u) for u in range(1,8) if all(z&u for z in Q) and check(F,S|{n:u},L)<=2)
        S[n]=v
        assert check(F,S,L)<=2
print(240,dict(L))
