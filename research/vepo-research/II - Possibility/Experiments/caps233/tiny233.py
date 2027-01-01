from front233 import *
from atomic_groups import Groups
def check(g,s,A):
    I=[x for x in range(g.universe+1)if not any(g.pred[b]&~x for b in bits(x))]
    X=explicit(s,A,I,0,len(A)-1,w)
    D=frontier(g,s,A,v)
    assert {c:p[0] for c,p in X.items()}=={c:p[0] for c,p in D.items()}
    for c,(gain,p) in D.items():
        path=unpack(s,len(A),p)
        assert all(x in I for x in path)
        assert gain==sum(r[i]for r,x in zip(A,path)for i in g.ids if x>>i&1)
        assert c==sum(changes(s,x,y) for x,y in zip(path,path[1:]))
    S=supported(D)
    for a in D:
        lo=max([Fraction(0)]+[Fraction(D[b][0]-D[a][0],b-a) for b in D if b>a])
        assert (a in S)==all(D[b][0]-lo*b<=D[a][0]-lo*a for b in D)
    return [p[0]for p in D.values()],S
v,w=Work(),Work()
print(check(Groups([0],[]),[1],[[2],[-3],[2]]))
print(check(Groups([0,1],[(-2,1)]),[1,1],[[1,3],[-5,1]]))
rng=Random(233)
for _ in range(96):
    d=rng.randint(1,6)
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(d)for i in range(j)if rng.randrange(4)==0])
    s=[rng.randint(1,4)for _ in g.ids]
    A=[[rng.randint(-10,10)for _ in g.ids]for _ in range(rng.randint(1,6))]
    check(g,s,A)
print(v,w)
