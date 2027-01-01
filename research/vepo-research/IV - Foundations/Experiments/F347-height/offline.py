from itertools import product,combinations
from functools import cache
from math import ceil
used=0
def charge(q=1):
    global used
    assert used+q<=870000
    used+=q
def tree(n,word):
    rest=set(range(n))
    adj=[[] for i in rest]
    for j,u in enumerate(word+(n-1,)):
        v=min(rest-set(word[j:]))
        adj[u].append(v)
        adj[v].append(u)
        rest.remove(v)
    q=[0]
    parent=[None]*n
    for x in q:
        for y in adj[x]:
            if y!=parent[x]:
                parent[y]=x
                q.append(y)
    return tuple(parent)
def depths(p):
    d=[0]*len(p)
    for v in range(1,len(p)):
        i=v
        while i:
            d[v]+=1
            i=p[i]
            assert d[v]<len(p)
    return d
def formula(p,P):
    d=depths(p)
    return max(a-1+ceil(sum(x>=a for x in d)/P) for a in set(d) if a)
def exact(p,P):
    @cache
    def solve(rem):
        if not rem:return 0
        leaves=rem-set(p[i] for i in rem)
        moves=[frozenset(s) for j in range(1,min(len(leaves),P)+1) for s in combinations(leaves,j)]
        charge(len(moves))
        return 1+min(solve(rem-move) for move in moves)
    return solve(frozenset(range(1,len(p))))
def compress(p,t,off,u,v):
    n=len(p)
    d=depths(p)
    order=sorted(range(n),key=d.__getitem__)
    q=t//3
    out=list(p)
    for i in order[q:]:
        if i==v:out[i]=u
        elif d[i]%q==off:out[i]=v
    return out
for n in range(2,7):
    trees=[tree(n,w) for w in product(range(n),repeat=n-2)]
    assert len(set(trees))==n**(n-2)
    for P in range(1,n):
        for p in trees:
            assert formula(p,P)==exact(p,P)
        for b in range(ceil((n-1)/P),n-1):
            t=1+(b*P-(n-1))//(P-1)
            l=max(0,n-1-(b-1)*P)
            best=n
            for p in trees:
                charge()
                if formula(p,P)>b:continue
                changed=sum(abs(i-p[i])!=1 and min(i,p[i])<t for i in range(1,n))
                best=min(best,changed)
            assert best>=max(1,l-1),(n,P,b,best,l,t)
    print(n,len(trees),used)
for n in (9,16,27):
    for p in ((None,)+tuple(range(n-1)),(None,)+tuple((j-1)//2 for j in range(1,n))):
        for t in range(6,n):
            q=t//3
            order=sorted(range(n),key=depths(p).__getitem__)
            for u in order[:q]:
                for v in order[q:]:
                    for off in range(q):
                        charge()
                        assert max(depths(compress(p,t,off,u,v)))<=t
print("units",used)

