from itertools import combinations, product

def valid(p):
    if sum(x==y for x,y in enumerate(p))!=1:
        return False
    for x in p:
        for _ in p:
            x=p[x]
        if p[x]!=x:
            return False
    return True

def edges(p):
    return {tuple(sorted((i,j))) for i,j in enumerate(p) if i!=j}

units=0
for n in range(3,6):
    V=range(n)
    P=[p for p in product(V,repeat=n) if valid(p)]
    units+=n**n
    assert len(P)==n**(n-1)
    E=list(map(edges,P))
    a=P.index(tuple(max(0,i-1) for i in V))
    b=P.index(tuple(min(n-1,i+1) for i in V))
    N=[[] for _ in P]
    for i,j in combinations(range(len(P)),2):
        d=sum(x!=y for x,y in zip(P[i],P[j]))
        units+=1
        N[i].append((d,j))
        N[j].append((d,i))
    # One adjacency record per pair for each budget. Build the two endpoint
    # components simultaneously by scanning all feasible edges in score order.
    for k in range(2,n):
        pay={(i,j) for i,j in combinations(V,2) if i<k and j>i+1}
        m=len(pay)
        def barrier(charged):
            H=list(range(len(P)))
            def rep(i):
                while H[i]!=i:
                    H[i]=H[H[i]]
                    i=H[i]
                return i
            def score(i):
                return (m if P[i][0]!=0 and P[i][-1]!=n-1 else 0)+2*len(E[i]&charged)
            seen=set()
            for i in sorted(H,key=score):
                seen.add(i)
                for d,j in N[i]:
                    if d<=k and j in seen:
                        H[rep(i)]=rep(j)
                if rep(a)==rep(b):
                    return score(i)
            raise ValueError
        # Count one activated table with its entire adjacency per unit.
        units+=2*len(P)
        z=barrier(pay)
        assert z==min(2,m) and barrier(set())==0
        print(n,k,len(P),m,z,'/',4*m)
print('units with replay',2*units)
assert 2*units<=1800000
