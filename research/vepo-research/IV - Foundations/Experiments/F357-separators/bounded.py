from itertools import combinations,product
units=0
def charge(k):
    global units
    assert units+k<=100000
    units+=k
for n in range(2,6):
    V=range(n)
    E=list(combinations(V,2))
    P=[[] for _ in V]
    for p in product(V,repeat=n):
        charge(1)
        R=[i for i in V if p[i]==i]
        if len(R)!=1:continue
        t=p
        for _ in V:t=tuple(p[x] for x in t)
        if len(set(t))==1:
            mask=sum(1<<E.index(tuple(sorted((i,j)))) for i,j in enumerate(p) if i!=j)
            P[R[0]].append((p,mask))
    def gap(A,B):
        global units
        charge(len(A)*len(B))
        return min(sum(x!=y for x,y in zip(p,q)) for p in A for q in B)
    graphs=pairs=miss=0
    for G in range(1<<len(E)):
        if n==5 and G.bit_count()>6:continue
        charge(1)
        T=[[p for p,m in row if m&G==m] for row in P]
        if not T[0]:continue
        graphs+=1
        N=[set() for _ in V]
        for i,(a,b) in enumerate(E):
            if G>>i&1:
                N[a].add(b)
                N[b].add(a)
        def dist(a,b,x=None):
            S={a}
            for i in range(n):
                if b in S:return i
                S|=set.union(*(N[v] for v in S))-{x}
        for a,b in (E if n<5 else E[:1]):
            pred=2+sum(dist(a,b,x)==None for x in V if x not in (a,b))
            assert pred==gap(T[a],T[b])
            pairs+=1
            miss+=pred!=dist(a,b)+1
    print(n,graphs,pairs,miss)
    if n==4:
        w=[0,2,1,0,2,1]
        T=[[p for p,m in row if sum(c for i,c in enumerate(w) if m>>i&1)==1] for row in P]
        assert len(T[0])==2 and gap(T[0],T[2])==3
        print('weighted',w,T[0],T[2])
print('units including replay',2*units)
assert 2*units<=200000
