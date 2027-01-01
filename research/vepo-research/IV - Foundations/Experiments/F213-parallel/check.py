from itertools import permutations,combinations_with_replacement
ops=0
def step():
    global ops
    assert ops<420000
    ops+=1
def fixed(n,G,worlds):
    # Use the union of permutation supports and certify tree conditions.
    s=0
    for w in worlds:s|=w
    adj=[set() for _ in range(2*n)]
    for i in range(n*n):
        if s>>i&1:
            u,v=divmod(i,n)
            adj[u].add(n+v)
            adj[n+v].add(u)
    def reach(A):
        seen=set()
        stack=[min(A)]
        while stack:
            v=stack.pop()
            if v not in seen:
                stack.extend((adj[v]&A)-seen)
                seen.add(v)
        return seen
    def tree(A):
        seen=set()
        E=0
        stack=[(None,min(A))]
        while stack:
            u,v=stack.pop()
            if v not in seen:
                if u is not None:E|=1<<(min(u,v)*n+max(u,v)-n)
                stack.extend((v,w) for w in sorted(adj[v]&A))
                seen.add(v)
        assert seen==A
        return E
    left=set(range(2*n))
    F=0
    while left:
        A=reach(left)
        left-=A
        t=len(A)//2
        m=sum(len(adj[v]) for v in A)//2
        if m<3*t-1:
            F|=tree(A)
            continue
        if m==3*t-1:
            col=next(v for v in A if v>=n and len(adj[v])==2)
            v=next(u for u in adj[col] if len(adj[u])==3)
        else:v=min(A)
        assert v<n
        B=A-adj[v]
        x=next(w for w in adj[v] if reach(B|{w})==B|{w})
        F|=tree(B|{x})
        for y in adj[v]-{x}:F|=1<<(n*v+y-n)
    Q=s&~F
    assert len({w&Q for w in worlds})==len(worlds)
    assert 2*max((Q&~w).bit_count() for w in worlds)<=G.bit_count()-n
for n in range(1,6):
    W=[sum(1<<(n*i+j) for i,j in enumerate(p)) for p in permutations(range(n))]
    sizes=[x for x in range(1,1<<n) if x.bit_count()<=3]
    count=0
    for rows in combinations_with_replacement(sizes,n):
        step()
        if any(sum(x>>j&1 for x in rows)>3 for j in range(n)):continue
        G=sum(x<<(n*i) for i,x in enumerate(rows))
        true=[w for w in W if not w&~G]
        if true:
            fixed(n,G,true)
            count+=1
    print(n,count,ops,flush=True)
