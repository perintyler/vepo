from lower222 import *
rng=Random(222)
checks=0
for _ in range(96):
    n,k=rng.randrange(1,8),rng.randrange(1,4)
    g=Groups(list(range(k)),[(-j,i)for i,j in combinations(range(1,k+1),2)if not rng.randrange(4)])
    R=[(rng.getrandbits(n),rng.getrandbits(n),rng.randrange(5),b,g.pred[b])for b in g.pred]
    w=Work()
    A=Model(n,g,R,w)
    J=next(j for j in sorted(range(A.all+1),key=int.bit_count)if bad(A,j)==None)
    p,L=project(A,J)
    bound,_=lower(A,p,L,w)
    for mode in range(3):
        d=Selector(p,L,w,mode)
        assert d.stats()[0]>=bound
        for m in range(1<<n):
            j,c=d.ask(A.hit(m))
            vals=[value(R,x,m)for x in A.B]
            assert vals[j]==min(vals) and c<=J.bit_count()
            checks+=1
print('checks',checks)
