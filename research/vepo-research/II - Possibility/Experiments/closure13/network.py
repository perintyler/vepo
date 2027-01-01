from graph import *
from collections import deque,defaultdict
from math import prod
from functools import cache
from circuit import solve

def certificates(f):
    adj=defaultdict(list)
    for c in f:
        if len(c)==2: adj[-c[0]].append(c[1])
    visits=0
    trees={}
    paths={}
    for c in f:
        if len(c)!=3: continue
        options=[]
        for v in c:
            if v>=0: continue
            start=-v
            if start not in trees:
                parent=trees[start]={start:None}
                todo=deque([start])
                while todo:
                    u=todo.popleft()
                    for w in adj[u]:
                        visits+=1
                        if w not in parent:
                            parent[w]=u
                            todo.append(w)
            for end in c:
                if end<0 or end not in trees[start]: continue
                path=[]
                x=end
                while x is not None:
                    path.append(x)
                    x=trees[start][x]
                options.append(tuple(reversed(path)))
        if not options: return None
        paths[c]=min(options,key=lambda p:(len(p),p))
    return paths,len(trees),visits

def optimum(f,g,work,fixed=None):
    """s-t min cut using Dinic. Binary clauses and units only."""
    s,t=0,len(g)+1
    adj=[[] for _ in range(t+1)]
    def edge(a,b,w):
        i,j=len(adj[a]),len(adj[b])
        adj[a].append([b,w,j])
        adj[b].append([a,0,i])
    def visit():
        if work['edges']>=30000000: raise RuntimeError('flow')
        work['edges']+=1
    infinity=1+sum(map(abs,g))
    for x,w in enumerate(g,1):
        if w>0: edge(s,x,w)
        if w<0: edge(x,t,-w)
    for u in fixed or ():
        edge(s,u,infinity) if u>0 else edge(-u,t,infinity)
    for c in f:
        if not c: return None
        if len(c)==1:
            u=c[0]
            edge(s,u,infinity) if u>0 else edge(-u,t,infinity)
        else:
            assert len(c)==2 and c[0]<0<c[1]
            edge(-c[0],c[1],infinity)
    flow=0
    while True:
        dist=[-1]*(t+1)
        dist[s]=0
        queue=deque([s])
        while queue:
            a=queue.popleft()
            for b,w,j in adj[a]:
                visit()
                if w and dist[b]==-1:
                    dist[b]=dist[a]+1
                    queue.append(b)
        if dist[t]<0: break
        it=[0]*(t+1)
        def push(a,cap):
            if a==t: return cap
            while it[a]<len(adj[a]):
                visit()
                e=adj[a][it[a]]
                b,w,j=e
                if w and dist[b]==dist[a]+1:
                    delta=push(b,min(cap,w))
                    if delta:
                        e[1]-=delta
                        adj[b][j][1]+=delta
                        return delta
                it[a]+=1
            return 0
        while delta:=push(s,infinity):
            flow+=delta
            if flow>=infinity: return None
    m=sum(bit(i) for i in range(1,t) if dist[i]>=0)
    score=sum(max(0,w) for w in g)-flow
    assert sat(f,m) and score==sum(g[i-1] for i in members(m))
    return score,-m

def guarded(f,g,guard,work):
    assert len(guard)<=10
    best=None
    for m in range(1<<len(guard)):
        fix={x if m>>i&1 else -x for i,x in enumerate(guard)}
        reduced=[tuple(v for v in c if -v not in fix) for c in f if not fix.intersection(c)]
        ans=optimum(reduced,g,work,fix)
        work['fibers']+=1
        if ans is not None:
            assert sat(f,-ans[1])
            best=ans if best is None else max(best,ans)
        else: work['infeasible']+=1
    return best

def count(imp):
    # Distinct reachability rows are the SCCs. Two classes compare
    # iff either representative reaches the other.
    ids=sorted({m:i for i,m in imp.items()}.values())
    adj={i:0 for i in ids}
    keep=sum(map(bit,ids))
    for i in ids:
        for j in members(imp[i]&keep&~bit(i)):
            adj[i]|=bit(j)
            adj[j]|=bit(i)
    work=Counter(classes=len(ids),comparabilities=sum(x.bit_count() for x in adj.values())//2)
    def components(m,comp):
        parts=[]
        while m:
            todo=m&-m
            m^=todo
            a=todo
            while todo:
                v=todo&-todo
                todo^=v
                work['rows']+=1
                neighbors=adj[v.bit_length()]
                if comp: neighbors=~neighbors
                z=m&neighbors
                todo|=z
                a|=z
                m^=z
            parts.append(a)
        return parts
    @cache
    def ways(m):
        if work['residuals']>=20000: raise RuntimeError('count')
        work['residuals']+=1
        if m.bit_count()<=1: return 1+int(m!=0)
        parts=components(m,False)
        if len(parts)>1:
            work['product']+=1
            return prod(ways(x) for x in parts)
        parts=components(m,True)
        if len(parts)>1:
            work['join']+=1
            return 1+sum(ways(x)-1 for x in parts)
        work['branch']+=1
        i=max(members(m),key=lambda v:(m&adj[v]).bit_count())
        return ways(m^bit(i))+ways(m&~(adj[i]|bit(i)))
    ans=ways(keep)
    ways.cache_clear()
    return ans,dict(work)

if __name__=='__main__':
    for name,f,g,opt in inputs():
        paths,k,vis=certificates(f)
        for c,p in paths.items():
            assert -p[0] in c and p[-1] in c
            assert all((-i,j) in f for i,j in zip(p,p[1:]))
        print(name,'certificates',k,vis,dict(Counter(len(p)-1 for p in paths.values())))
        print('paths',sorted(paths.items()))
        links,_=from_edges(f,len(g))
        ans,work=count(links)
        assert ans==opt[0]
        flow=Counter()
        graph=tuple(c for c in f if len(c)==2)
        assert optimum(graph,g,flow)==tuple(opt[1:])
        scans=flow['edges']
        alt=[(i*17+7)%31-15 for i in range(len(g))]
        target=solve(f,alt,Circuit())[0][1:]
        assert optimum(graph,alt,flow)==target
        print('count',work,'flow original perturbed',scans,flow['edges']-scans,'alt',target[0],flush=True)
