from itertools import combinations
from collections import Counter,deque
from row_hint import certify


class Builder:
    def __init__(self):
        self.g={}
    def node(self,*ps):
        v=len(self.g)
        self.g[v]=list(ps)
        return v
    def path(self,k,*ps):
        vs=[self.node(*ps)]
        for _ in range(k-1):
            vs.append(self.node(vs[-1]))
        return vs[::-1]


def dense(s):
    b=Builder()
    private=[b.path(3*s)[0] for _ in range(s)]
    route={(i,j):b.path(s,private[i],private[j]) for i,j in combinations(range(s),2)}
    common=b.path(s+1,*private)
    u=b.node(common[0],*(p[0] for p in route.values()))
    tips=[b.node(u,p) for p in private]
    plans={(tips[i],tips[j]):{u,tips[i],tips[j],*p} for (i,j),p in route.items()}
    return b.g,plans,{*tips,u,*common}


def binary(k):
    b=Builder()
    v=[b.path(4*k)[0] for _ in range(k)]
    join=[b.node(x) for x in v]
    branches=set()
    def fan(ends):
        if len(ends)==1:
            return ends[0]
        m=len(ends)//2
        x=b.node(fan(ends[:m]),fan(ends[m:]))
        branches.add(x)
        return x
    shared=set(join)
    trunk=b.path(k+1,fan(join))
    shared.update(trunk+list(branches))
    def merge(root,count):
        if count==1:
            return [root]
        a,c=b.node(root),b.node(root)
        shared.update([a,c])
        return merge(a,count//2)+merge(c,count//2)
    # Departures each pay one input edge to a binary merger and one to a local route.
    inputs=merge(trunk[0],k//2)
    plans={}
    for i in range(k):
        route=b.path(k,join[i])
        u=b.node(inputs[i//2],route[0])
        a,c=b.node(u,v[i]),b.node(u)
        plans[a,c]={a,c,u,*route,join[i]}
        shared.update([a,c,u])
    indeg=Counter(y for row in b.g.values() for y in row)
    assert max(indeg.values())<=2 and max(map(len,b.g.values()))<=2
    return b.g,plans,shared


def exact(g,queries,stats):
    # Edges go to smaller vertex IDs by construction.
    tips=sorted(set().union(*queries))
    start=[0]*len(g)
    for i,v in enumerate(tips):
        start[v]=1<<i
    masks=[start[a]|start[b] for a,b in queries]
    dp={tuple(start): (0,1)}
    for v in reversed(g):
        new={}
        stats['states']+=len(dp)
        assert stats['states']<=2000000
        def add(key,cost,ways):
            prior,old=new.get(key,(10**9,0))
            if cost<=prior:
                new[key]=(cost,ways+(old if cost==prior else 0))
        for mark,(cost,ways) in dp.items():
            m=mark[-1]
            if all(m&p in (0,p) for p in masks):
                add(mark[:-1],cost,ways)
            if m:
                push=list(mark[:-1])
                for y in g[v]:
                    assert y<v
                    push[y]|=m
                add(tuple(push),cost+1,ways)
        dp=new
    return dp[()]


def test():
    stats=Counter()
    for build,sizes,small in [(dense,range(3,8),4),(binary,(2,4,8,16),4)]:
        for n in sizes:
            g,plans,shared=build(n)
            union=set().union(*plans.values())
            for pair,local in plans.items():
                a,b=pair
                u,=set(g[a])&set(g[b])
                for selected in (local,shared):
                    truth=(pair,u,u)
                    assert certify({x:g[x] for x in selected},pair,(1,1))==truth
                for x in local:
                    assert certify({y:g[y] for y in local-{x}},pair,(1,1)) is None
                    stats['deletions']+=1
                stats['pairs']+=1
                if n<=small:
                    assert exact(g,[pair],stats)==(len(local),1)
            answer=exact(g,plans,stats) if n<=small else None
            if answer:
                assert answer[0]<=len(shared)
                if build is dense:
                    assert answer[0]==len(shared)
            print(build.__name__,n,len(g),len(plans),len(union),len(shared),answer)
    print(dict(stats))


if __name__=='__main__':
    test()
