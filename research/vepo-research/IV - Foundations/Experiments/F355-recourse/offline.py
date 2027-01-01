from itertools import product
used=0
def trees(n):
    global used
    V=set(range(n))
    for w in product(V,repeat=n-2):
        edges=[]
        rest=set(V)
        for i,j in enumerate(w+(n-1,)):
            v=min(rest-set(w[i:]))
            rest.remove(v)
            edges.append((j,v))
        for root in range(n):
            used+=n
            assert used<=875000
            parent=[None]*n
            parent[root]=root
            q=[root]
            for j in q:
                for x,y in edges:
                    if y==j:x,y=y,x
                    if x==j and parent[y] is None:
                        parent[y]=j
                        q.append(y)
            yield tuple(parent),sum(abs(x-y)!=1 for x,y in edges),root

assert sum(n**(n-1)*(n+3+5+11) for n in range(2,7))<875000
for n in range(2,7):
    choices=list(trees(n))
    assert len(set(choices))==n**(n-1)
    a=[max(0,i-1) for i in range(n)]
    b=[min(n-1,i+1) for i in range(n)]
    for tau in (0,1,4):
        gap=tau+1
        for step in range(2*gap+1):
            used+=len(choices)
            assert used<=875000
            counts=[3*gap]+[0]*(n-2)+[2*gap+step]
            feasible=[p for p,k,r in choices if k*gap+max(counts)-counts[r]<=tau]
            assert feasible and all(list(p) in (a,b) for p in feasible)
            if step==0:assert feasible==[tuple(a)]
            if step==2*gap:assert feasible==[tuple(b)]
    print(n,len(choices),sum(x!=y for x,y in zip(a,b)),used)
print("units",used)

