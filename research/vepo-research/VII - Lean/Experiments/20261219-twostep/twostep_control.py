"""Enumerate count vectors and independently evaluate unit-edge DAGs."""
from itertools import combinations,combinations_with_replacement
from collections import deque


def graph(d,p,keep):
    g={i:[] for i in range(3*d+1)}
    for i in range(d):
        y=2*d+1+i
        g[i]=[y]+[d+j for j in range(d) if j!=i]
        if i>=p:
            g[y].append(d+i)
        if keep:
            g[y if i<p else i].append(2*d)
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
    assert max(v for i in range(d) for v in a[i].values())<=2
    seed=tuple(i for i in range(d) for _ in range(1 if i<k else k+1))
    assert winner(a,seed)==2*d and winner(b,seed)!=2*d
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
    if (d,k)==(4,2):
        assert winner(a,(0,1,2,2,3,3),8)==8
    return checked


def comparable():
    # visible 0=a,1=b, internal 2=j,3=i,4=h
    g={0:[3],1:[2,4],2:[0,3],3:[4],4:[]}
    a=rows(g)
    b=rows({x:[y for y in ys if y!=4] for x,ys in g.items()})
    assert max(v for x in (0,1) for v in a[x].values())==2
    diffs=[w for n in range(2,5) for w in combinations_with_replacement((0,1),n)
           if full(a,w)!=full(b,w)]
    assert diffs==[(0,1,1,1)]
    print("comparable",diffs)


if __name__=="__main__":
    comparable()
    count=0
    for d in range(2,6):
        for k in (range(d+1) if d<5 else [2,3]):
            count+=check(d,k,None)
            print("inputs",d,"expensive",k,"threshold",d+k*(d-k))
    for k in (1,2,3):
        for e in combinations(range(3),k):
            count+=check(3,1,e)
    print("verified vectors",count)
    assert count+21840+12<50000
