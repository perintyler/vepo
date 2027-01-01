from test_events import A,B
from guards import Plan,compile_edits,prefixes
from events import minimum
from collections import Counter,deque
from itertools import product
stats=Counter()
for paths in [(b'a',b'a/x',b'a/y',b'b',b'b/x'),(b'a',b'a/x',b'a/x/y',b'a/x/z',b'a/y')]:
    conflict=[[j for j,q in enumerate(paths) if p in prefixes(q) or q in prefixes(p)] for p in paths]
    roots=tuple(p for p in paths if b'/' not in p)
    states=[s for s in product(range(3),repeat=len(paths)) if not any(
        x and any(s[j] for j in conflict[i]) for i,x in enumerate(s))]
    def leaves(s):
        return tuple((p,(None,A,B)[x]) for p,x in zip(paths,s) if x)
    def bit(i):
        return 1<<roots.index(paths[i]) if paths[i] in roots else 0
    for s in states:
        q=deque([(s,0)])
        dist={(s,0):0}
        def push(t,m):
            stats['edges']+=1
            if (tuple(t),m) not in dist:
                dist[tuple(t),m]=d+1
                q.append((tuple(t),m))
        while q:
            x,m=q.popleft()
            d=dist[x,m]
            for i,v in enumerate(x):
                mask=m|bit(i)
                if not any(x[j] for j in conflict[i]):
                    for a in [1,2]:
                        z=list(x)
                        z[i]=a
                        push(z,mask)
                if v:
                    z=list(x)
                    z[i]=0
                    push(z,mask)
                    for j,w in enumerate(z):
                        if i!=j and not w and not any(z[t] for t in conflict[j]):
                            y=z.copy()
                            y[j]=v
                            push(y,mask|bit(j))
        for y in states:
            plan=Plan(roots,leaves(s),leaves(y))
            z=minimum(plan,A)
            assert compile_edits(z.atoms)==plan
            assert len(z.atoms)==dist[y,(1<<len(roots))-1],(plan,z,dist[y,(1<<len(roots))-1])
            stats['targets']+=1
            stats['events']+=z.events
            stats['opt']+=len(z.atoms)
            stats['orders']+=z.orders
            stats['matching']+=z.matchings
        assert stats['edges']<1900000
print(stats)
