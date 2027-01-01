from direct527 import *
rng=Random(527)
total=0
for n in range(1,9):
    for _ in range(40):
        d=Diagram(n)
        G=[(i,j) for i in range(1,n+1) for j in range(i+1,n+1) if not rng.randrange(5)]
        L=base(d,G)
        vis=[]
        for i in range(1,n+1):
            u=rng.randrange(i)
            if not u:q=rng.randrange(2)
            else:q=d.apply(vis[u-1],d.literal(rng.choice([-u,u])))
            vis.append(q)
        q=canonical(d,L,G,vis)
        groups=defaultdict(list)
        for x in range(1<<n):
            if not value(d,L,x):continue
            m=sum(digit(i) for i,t in enumerate(vis,1) if value(d,t,x))
            groups[m,x&m].append(x)
            total+=1
        for (m,y),X in groups.items():
            a=least(X[0],G,m)
            assert a==min(X)
            assert [x for x in X if value(d,q,x)]==[a]
        assert size(d,q)[0]==len(groups)==projection(d,L,vis,Work())[0]
d=Diagram(1)
# Nontranscript example. a=1 hides itself, a=0 reveals itself.
assert size(d,canonical(d,1,[],[d.literal(-1)]))[0]==1
assert projection(d,1,[d.literal(-1)],Work())[0]==2
print('320 cases',total,'legal worlds, one trap')
