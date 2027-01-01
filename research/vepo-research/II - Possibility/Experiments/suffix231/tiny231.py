from suffix231 import *
rng=Random(231)
w=Work()
def check(g,s,A,k):
    I=[x for x in range(g.universe+1)if all(not g.pred[b]&~x for b in bits(x))]
    V=dict.fromkeys(I,0)
    for r in A:
        w.charge('dp',len(I)**2)
        V={x:sum(r[i]for i in g.ids if x>>i&1)+max(c-k*changes(s,x,y)for y,c in V.items())for x in I}
    v,p=optimize(g,s,A,k,1,w)
    assert all(x in I for x in p)
    assert v==max(V.values())==sum(r[i] for r,x in zip(A,p)for i in g.ids if x>>i&1)-k*sum(changes(s,x,y)for x,y in zip(p,p[1:]))
    return v,p
print(check(Groups([0,1,2],[(-2,1),(-3,1)]),[1]*3,[[100,0,0],[100,7,0],[100,-7,0],[100,0,7]],1))
print(check(Groups([0,1,2],[(-2,1),(-3,1)]),[1]*3,[[-2,0,0],[30,0,0],[30,10,10]],1))
for _ in range(128):
    d=rng.randrange(1,7)
    s=[rng.randrange(1,5)for _ in range(d)]
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(1,d)for i in range(j)if i==0 or rng.randrange(4)==0])
    A=[[rng.randrange(-250,250)]+[rng.choice([0,0,0,200]+([-200]if not g.succ[1<<i]else [])) for i in range(1,d)]for _ in range(rng.randrange(1,13))]
    check(g,s,A,rng.randrange(4))
print(w)
