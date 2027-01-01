from test_shortest import target,A,B
from shortest import shortest
from itertools import product
from collections import deque,Counter
from guards import compile_edits
stats=Counter()
for n in range(1,5):
    states=list(product([None,A,B],repeat=n))
    for x in states if n<=3 else states[::6]:
        q=deque([(x,0)])
        dist={(x,0):0}
        def push(z,m):
            stats['arcs']+=1
            key=tuple(z),m
            if key not in dist:
                dist[key]=d+1
                q.append(key)
        while q:
            state,mask=q.popleft()
            d=dist[state,mask]
            for i,v in enumerate(state):
                m=mask|1<<i
                for a in (A,B,None):
                    if v is None and a is None:continue
                    z=list(state)
                    z[i]=a
                    push(z,m)
                if v is not None:
                    for j,w in enumerate(state):
                        if w is None:
                            z=list(state)
                            z[j],z[i]=v,None
                            push(z,m|1<<j)
        for y in states:
            g=target(x,y)
            s=shortest(g,A)
            assert compile_edits(s.atoms)==g
            assert len(s.atoms)==dist[y,(1<<n)-1],(x,y,s)
            stats['targets']+=1
            stats['exception']+=s.overhead
            stats['cost']+=len(s.atoms)
        stats['states']+=len(dist)
print(stats)
