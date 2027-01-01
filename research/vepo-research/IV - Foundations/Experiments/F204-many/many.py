from itertools import permutations
ops=0
def split(n,t):
    return [(n+i)//t for i in range(t)]
for n in range(1,9):
    for R in range(3,9):
        a=n//2
        N=n-a
        d=a-a//(R-1)
        d=min(d,N-N//(R-1))
        xs=split(d,R-2)
        ys=split(N,R-1)[::-1]
        # leave enough columns for all early y choices even for p small?
        assert d<=N
        def c(seq):
            return (sum(seq)**2+sum(x*x for x in seq))//2
        bound=a*(n-d)+c(xs)+c(ys)
        hi=0
        for p in permutations(range(n)):
            assert ops<335107
            ops+=1
            cols=set(range(n-d))-set(p[:a])
            X=[i for i in range(a) if p[i]>=n-d]
            V=set(range(n-d,n))
            Y=set(range(a,n))
            q=a*(n-d)
            for x,y in zip(xs,ys):
                A=X[:x]
                X=X[x:]
                B=sorted(cols)[:y]
                q+=len(V)*len(A)+len(Y)*len(B)
                V.difference_update(p[i] for i in A)
                cols.difference_update(B)
                Y.difference_update(p.index(j) for j in B)
            assert not X
            assert len(cols|V)==len(Y)
            q+=len(Y)**2
            assert q<=bound,(n,R,p,q,bound)
            hi=max(hi,q)
        print(n,R,bound,hi,ops)
