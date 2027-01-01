"""Enumerate count vectors and independently evaluate unit-edge DAGs."""
from itertools import combinations,combinations_with_replacement
from collections import deque


def graph(d,k,keep):
    t=2*d
    g={i:[] for i in range(2*d+1+d*(k+1))}
    for i in range(d):
        path=[i]+[t+1+d*n+i for n in range(k+1)]
        for x,y in zip(path,path[1:]):
            g[x].append(y)
        g[i]+=list(range(d+i+1,2*d))
        g[path[k]]+=list(range(d,d+i))+([t] if keep else [])
        g[path[k+1]].append(d+i)
    return g


def rows(g):
    def bfs(x):
        q,r=deque([x]),{x:0}
        while q:
            a=q.popleft()
            for b in g[a]:
                if b not in r:
                    q.append(b)
                    r[b]=r[a]+1
        return r
    return {x:bfs(x) for x in g}


def winner(r,w,priority=-1):
    if len(w)<2:
        return None
    feasible=set.intersection(*(set(r[x]) for x in w))
    return min(feasible,key=lambda j:(sum(r[x][j] for x in w),j!=priority,j),default=None)


def full(r,w):
    m=tuple(i for i in dict.fromkeys(w) if all(i==j or i not in r[j] for j in w))
    return m,winner(r,w),winner(r,m)


def check(d,k,extra):
    h,g=graph(d,k,True),graph(d,k,False)
    labels=list(range(d))
    if extra:
        start=len(h)
        for dag in (h,g):
            dag[start]=list(extra)
            dag[start+1]=[start,0]
        labels.extend([start,start+1])
    a,b=rows(h),rows(g)
    assert max(v for i in range(d) for v in a[i].values())==k+2
    seed=tuple(i for i in range(d) for _ in range((k+1)**i))
    assert winner(a,seed)==2*d and winner(b,seed)==d
    checked=0
    first=[]
    for n in range(2,len(seed)+1):
        for w in combinations_with_replacement(labels,n):
            checked+=1
            if full(a,w)!=full(b,w):
                assert n==len(seed) and winner(a,w)==2*d
                first.append(w)
    assert seed in first
    if not extra:
        assert first==[seed]
    if (d,k)==(3,1):
        assert winner(a,(0,1,2,2),6)==6
    return checked


if __name__=="__main__":
    count=0
    for d,k in [(2,0),(2,3),(3,0),(3,1),(3,2),(4,1)]:
        count+=check(d,k,None)
        print("inputs",d,"cost cap",k+2,"threshold",sum((k+1)**i for i in range(d)))
    for k in (1,2,3):
        for e in combinations(range(3),k):
            count+=check(3,1,e)
    print("verified vectors",count)
    assert count<45000
