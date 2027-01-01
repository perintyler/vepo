"""Finite checks of winner preservation and one partially known counterexample."""
from itertools import permutations
from pending_check import witness


def distances(n, arcs):
    a = [[0 if x==y else 1000 for y in range(n)] for x in range(n)]
    for x,y in arcs:
        a[x][y] = 1
    for i,r in enumerate(a):
        for x in a:
            for j,z in enumerate(r):
                x[j]=min(x[j],x[i]+z)
    return a


def winner(D,w):
    if len(w)<2:
        return None
    cost,x=min((sum(D[i][x] for i in w),x) for x in range(len(D)))
    return x if cost<1000 else None


def result(D,w):
    top=tuple(i for i in dict.fromkeys(w) if all(i==j or D[j][i]==1000 for j in w))
    return top,winner(D,w),winner(D,top)


def stars(n,K,U):
    D=distances(n,K)
    return [distances(n,K|{(p,x) for p in U if D[x][p]==1000}) for x in range(n)]


def partial():
    # Fresh 0, tips 1,2. Long chain to q=7 and on to p=11 and incumbent 12.
    K={(1,3),(3,4),(4,5),(5,6),(6,13),(13,14),(14,7),(2,7),(4,11),(1,12),
       (7,8),(8,9),(9,10),(10,11),(11,12)}
    S=stars(15,K,{7,11})
    w=(1,2)
    print("default and targets",result(distances(15,K),w),[result(s,w)[1] for s in S])
    assert result(distances(15,K),w)==(w,12,12)
    assert all(result(s,w)==(w,12,12) for s in S[1:])
    assert result(S[0],w)==(w,0,0)


if __name__=="__main__":
    partial()


def small():
    named = {1,2,3}
    edges = list(permutations(range(4),2))
    words = ((1,2),(2,1),(1,1,2),(1,2,3),(1,3,2,3),(3,2),(3,3),())
    count = dags = changes = 0
    for bits in range(1<<len(edges)):
        G={e for i,e in enumerate(edges) if bits>>i & 1}
        D=distances(4,G)
        if any(D[y][x]<1000 for x,y in G):
            continue
        dags+=1
        for mask in range(8):
            U={x for x in named if mask>>(x-1)&1}
            if any(x in named-U and y==0 for x,y in G):
                continue
            K={(x,y) for x,y in G if x in named-U}
            old=distances(4,K)
            S=stars(4,K,U)
            rows = {i:None if i in U else [j for a,j in K if a==i] for i in named}
            for w in words:
                target = witness(rows,w)
                different = {x for x in named if result(S[x],w)!=result(old,w)}
                assert target in different if different else target is None
                count+=1
                x=winner(D,w)
                if x is not None:
                    assert winner(S[x],w)==x
                if result(D,w)!=result(old,w):
                    changes+=1
                    assert any(result(s,w)!=result(old,w) for s in S[1:])
    assert dags==543 and count<50000
    print("DAGs",dags,"checks",count,"changed",changes)


if __name__=="__main__":
    small()
