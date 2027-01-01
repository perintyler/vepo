from fractions import Fraction as F
units=0
for k in range(4,11):
    L=((2**k-3)//k+1)//2
    A=[(0,0),(0,2*L)]
    B=[(0,L),(0,L)]
    for i in range(1,k+1):
        for t in range(1,2*L):
            A.append((i,t))
            B.append((i,t))
    n=len(A)
    assert n<2**k
    den=n*(L+1)
    assert units+(k+4)*(k+1)*n<=750000
    units+=(k+4)*(k+1)*n
    def vector(x):
        i,t=x
        return [F(1+t,den)]+[F(1+L*(i==j),n+(2*L-1)*L) for j in range(1,k+1)]
    P,Q=[[vector(x) for x in H] for H in (A,B)]
    assert all(sum(col)==1 for T in (P,Q) for col in zip(*T))
    def dist(p,q,drop=-1):return max(abs(x-y) for j,(x,y) in enumerate(zip(p,q)) if j!=drop)
    assert min(dist(P[0],q) for q in Q)==F(L,den)
    assert max(dist(p,q) for p,q in zip(P,Q))==F(L,den)
    for drop in range(k+1):
        def key(x):return x[:drop]+x[drop+1:]
        U,V=sorted(P,key=key),sorted(Q,key=key)
        if drop:
            # Keep visible identity groups together, then monotone height.
            U,V=(sorted(H,key=lambda x:key(x)[1:]+x[:1]) for H in (P,Q))
        assert max(dist(p,q,drop) for p,q in zip(U,V))<=F(1,den)
    print(k,n,L,den)
print('units with replay',2*units)
