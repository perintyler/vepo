def project(a,b,w,hits,pairs,charge):
    n=a+b
    lengths=(a,b)
    assert 1<=a and 1<=b and a*b<=4096 and 2<=w<=n
    # 0 is true and 1 is false. Even variables encode A_i before B_j.
    g=[set() for _ in range(2*a*b+2)]
    def arc(p,q):
        if p!=1 and q!=0 and p!=q:
            g[p].add(q)
            g[q^1].add(p^1)
    def fix(q):
        arc(0,q)
    arc(1,0)  # The constant is enforced below.
    g[1].add(0)
    def by(c,i,t):
        if i<=0:return 0
        if t<i or i>lengths[c]:return 1
        j=t+1-i
        if j>lengths[1-c]:return 0
        u,v=(j,i) if c else (i,j)
        return 2*((u-1)*b+v)+c
    def limit(c,i,d,j):
        for t in range(i,i+lengths[1-c]+1):
            arc(by(c,i,t),by(d,j,t+w))
    for i in range(1,a+1):
        for j in range(1,b+1):
            t=i+j-1
            arc(by(0,i,t),by(0,i,t+1))
            arc(by(0,i,t),by(0,i-1,t-1))
    for c,m in enumerate(lengths):
        fix(by(c,1,w))
        fix(by(c,m,n-w)^1)
        for i in range(1,m):
            limit(c,i,c,i+1)
    for t,i in hits:
        fix(by(0,i,t))
        fix(by(1,t-i,t))
    extreme={}
    for c,i,j in pairs:
        lo,hi=extreme.get((c,i),(j,j))
        extreme[c,i]=min(lo,j),max(hi,j)
    for (c,i),(lo,hi) in extreme.items():
        fix(by(c,i,i+lo-1))
        limit(c,i,1-c,hi)
    size=sum(map(len,g))
    charge(size)
    # Iterative Kosaraju. Contraposition gives the transpose.
    order=[]
    seen=set()
    for x in range(len(g)):
        if x in seen:continue
        stack=[x]
        while stack:
            u=stack.pop()
            if u<0:
                order.append(~u)
            elif u not in seen:
                seen.add(u)
                stack.append(~u)
                stack.extend(g[u])
    comp=[-1]*len(g)
    groups=[]
    for x in reversed(order):
        if comp[x]>=0:continue
        group=[]
        stack=[x]
        while stack:
            u=stack.pop()
            if comp[u]<0:
                comp[u]=len(groups)
                group.append(u)
                stack.extend(v^1 for v in g[u^1])
        groups.append(group)
    if any(comp[j]==comp[j+1] for j in range(0,len(g),2)):return None
    reach=[0]*len(groups)
    for k in reversed(range(len(groups))):
        mask=1<<k
        for u in groups[k]:
            for v in g[u]:
                assert comp[v]>=k
                mask|=reach[comp[v]]
        reach[k]=mask
    def possible(p,q):
        return not ((reach[comp[p]]|reach[comp[q]]) &
                    ((1<<comp[p^1])|(1<<comp[q^1])))
    out={}
    for t in range(1,n):
        left=max(0,t-b)
        right=min(a,t)
        thresholds=[by(0,i,t) for i in range(left,right+2)]
        free={comp[p] for p in thresholds if possible(p,p) and possible(p^1,p^1)}
        opts=[i for i,p,q in zip(range(left,right+1),thresholds,thresholds[1:])
             if possible(p,q^1)]
        assert len(opts)==1+len(free)
        out[t]=tuple(opts)
    return out
