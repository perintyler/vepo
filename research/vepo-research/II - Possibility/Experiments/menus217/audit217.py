from menu217 import *
for t,n,g,R,cv in fixtures():
    w=Work()
    bases,req,z,exact=analyze(g,R,n,w)
    if t=='021':
        X,Y=bases
        assert not X&~Y and z==2
        T=varying(R,bases)
        [(p,q,c,y)]=[(b&~a,a,c,y)for a,b,c,y in T if b&~a]
        charges=[sum(k for a,b,k,y in T if i&a and not b&~q)for i in bits(p)]
        assert min(charges)>=c
        print(t,"domination",len(charges),min(charges),c)
        bases=[Y]
    goals=[]
    for x in bases:
        j=candidates(g,R,w).index(x)
        m=req[1<<j]if len(bases)>1 else (1<<n)-1
        gains=[0]*len(g.ids)
        for a,b,c,y,_ in R:
            if y:gains[y.bit_length()-1]+=c*(int(bool(m&a))-int(bool(m&b)))
        v,goal=optimize(g,gains,w)
        assert v==value(R,0,m)-value(R,x,m)
        goals.append(goal)
        print(t,x,list(b.bit_length()-1 for b in bits(m))[:3],m.bit_count(),value(R,x,m))
    assert all(common(g,p,w)==None for p in combinations(goals,2))
rng=Random(217)
tested=0
for trial in range(96):
    n,k=rng.randrange(1,8),rng.randrange(1,8)
    g=Groups(list(range(k)),[(-i,j)for i in range(1,k+1) for j in range(1,i)if not rng.randrange(4)])
    R=[(rng.getrandbits(n),rng.getrandbits(n),rng.randrange(5),b,g.pred[b])for b in g.pred]
    w=Work()
    C=candidates(g,R,w)
    legal=[x for x in range(1<<k) if not any(g.pred[b]&~x for b in bits(x))]
    def price(x):return [value(R,x,m)for m in range(1<<n)]
    L={x:price(x)for x in legal}
    assert all(any(all(i<=j for i,j in zip(L[z],vals))for z in C)for vals in L.values())
    tested+=len(L)*(1<<n)
print("prices",tested)
