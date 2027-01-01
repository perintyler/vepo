from project569 import *
from random import Random
rng=Random(569)
w=Work()
for k in range(200):
    n=rng.randrange(1,20)
    m=rng.randrange(1,70)
    x={j:bool(rng.getrandbits(1)) for j in range(n)}
    rows=[(0,0,1,rng.getrandbits(n),0) for j in range(m)]
    from contextlib import redirect_stdout
    from io import StringIO
    with redirect_stdout(StringIO()):C=to_columns(rows,x,w)
    for j in x:
        assert all((C[j]>>i&1)==(x[j]^bool(y>>j&1)) for i,(_,_,_,y,_) in enumerate(rows))
    paths=defaultdict(list)
    F=[]
    starts=[[] for _ in rows]
    for j in x:
        path=j%3
        t=j//3
        F.append((path,t))
        paths[path].append((t,C[j],1))
        for i in range(1,m):
            if (C[j]>>i&1)!=(C[j]>>(i-1)&1):starts[i].append(j)
    for path,patterns,events in partition(F,paths,starts,w):
        assert len(set(patterns))==len(patterns)
        for i in range(m):
            v=patterns[events[bisect_right(events,(i,len(patterns)))-1][1]]
            assert v==sum(1<<t for t,a,b in paths[path] if a>>i&1)
print(dict(w))
