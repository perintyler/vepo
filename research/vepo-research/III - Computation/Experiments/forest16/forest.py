"""Offline rounding of an integral boundary selection. Vertices numbered 0..n-1.
Edges are (earlier, later, payload bytes, reward). No floating arithmetic.
"""
from collections import Counter

def round_plan(n, edges, audit=None):
    m=len(edges)
    work=Counter()
    incidence=[[] for _ in range(n)]
    balance=[0]*n
    for i,(a,b,w,p) in enumerate(edges):
        assert 0<=a<b<n and min(w,p)>=0
        incidence[a].append(i)
        incidence[b].append(i)
        balance[a]+=p
        balance[b]-=p
    for row in incidence:
        row.sort(key=lambda i:(edges[i][2],i), reverse=True)
    marked={row[0] for row in incidence if row}
    adj=[[] for _ in range(n)]
    for i in sorted(marked):
        a,b,*_=edges[i]
        adj[a].append(b)
        adj[b].append(a)
    pairs=[[] for _ in edges]
    for row in incidence:
        rest=[i for i in row if i not in marked]
        for i,j in zip(rest[::2],rest[1::2]):
            pairs[i].append(j)
            pairs[j].append(i)
    palette=[-1]*m
    classes=[set() for _ in range(3)]
    for i in range(m):
        if i in marked: continue
        assert len(pairs[i])<=2
        palette[i]=min({0,1,2}-{palette[j] for j in pairs[i]})
        classes[palette[i]].add(i)
    # Parent, depth, closed-open Euler intervals and binary lifting.
    depth=[0]*n
    parent=[-1]*n
    enter=[-1]*n
    stop=[-1]*n
    root=[-1]*n
    order=[]
    for x in range(n):
        if enter[x]>=0: continue
        stack=[(x,x)]
        while stack:
            v,u=stack.pop()
            if u<0:
                stop[v]=len(order)
                continue
            assert enter[v]<0
            enter[v]=len(order)
            order.append(v)
            root[v]=x
            parent[v]=u
            if v!=u: depth[v]=depth[u]+1
            stack.append((v,-1))
            for y in adj[v]:
                if y!=u: stack.append((y,v))
    assert len(marked)==n-len(set(root))
    D=max(depth,default=0)
    jump=[parent]
    for _ in range(1,D.bit_length()):
        last=jump[-1]
        jump.append([last[i] for i in last])
    def anc(a,b):
        work['ancestor']+=1
        return enter[a]<=enter[b]<stop[a]
    def lca(a,b):
        if anc(a,b): return a
        for level in reversed(jump):
            if not anc(level[a],b): a=level[a]
        return parent[a]
    # Scale r^k by 6^(2D), r=-1/6.
    power=[1]
    for _ in range(2*D): power.append(-6*power[-1])
    power.reverse()
    work['power_bits']=power[0].bit_length()
    tree=[0]*(n+1)
    def add(i,value):
        i+=1
        while i<=n:
            work['fenwick']+=1
            tree[i]+=value
            i+=i&-i
    def prefix(i):
        s=0
        while i:
            work['fenwick']+=1
            s+=tree[i]
            i-=i&-i
        return s
    events=[[] for _ in range(n)]
    for i,p in enumerate(balance):
        add(enter[i],p*power[depth[i]])
    for a,b,_,p in edges:
        if enter[b]<enter[a]: a,b=b,a
        events[a].append((b,-p*power[depth[b]]))
        if root[a]==root[b]:
            z=lca(a,b)
            if z!=a:
                events[z].append((a,-p*power[depth[a]+depth[b]-depth[z]]))
    sign=[0]*n
    for v in order:
        coef=prefix(stop[v])-prefix(enter[v])
        if depth[v]%2: coef=-coef
        if audit: audit(v,coef,sign,parent,depth,order)
        sign[v]=1 if coef>=0 else -1
        for u,w in events[v]:
            work['events']+=1
            assert enter[v]<enter[u]
            add(enter[u],sign[v]*w)
    assert work['events']<=2*m
    cut={i for i,(a,b,_,_) in enumerate(edges) if sign[a]>0>sign[b]}
    independent=[0]*n
    coef=balance.copy()
    for v in range(n):
        independent[v]=1 if coef[v]>=0 else -1
        for i in incidence[v]:
            a,b,_,p=edges[i]
            if a==v: coef[b]-=p*independent[v]
    base={i for i,(a,b,_,_) in enumerate(edges) if independent[a]>0>independent[b]}
    return marked,cut,classes,base,work

