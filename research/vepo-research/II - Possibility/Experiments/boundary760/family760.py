from boundary760 import *
from types import SimpleNamespace
from collections import Counter
from itertools import count
from math import prod
for k in range(1,7):
    g=count(1)
    m=[]
    rows=[]
    cost=Counter()
    vis=set()
    seq=[]
    for j in range(k):
        n=1+len(vis)
        m.append(n)
        h=next(g)
        y=next(g)
        cost[h]=1
        vis.add(y)
        rows.extend([(-h,y),(h,-y)])
        for _ in range(n):
            x,z=next(g),next(g)
            rows.extend([(-h,-x,z),(h,-z),(x,-z)])
            vis.add(x)
            cost[z]=1
            seq.extend([z,x])
        seq.extend([h,y])
        for _ in range(n):
            t=next(g)
            vis.add(t)
            seq.append(t)
    assert len(set(seq))==len(seq)
    a=SimpleNamespace(visible=vis,cost=cost,channels={},on=set(),base=0,bad=False,rows=rows)
    z=Histogram(seq)
    t=z.solve(a,seq)
    v=len(vis)
    assert t==(1<<v,sum(2+n for n in m)<<(v-2),0,1<<(v-k))
    print(k,m,v,prod(n+1 for n in m),dict(z.w))
