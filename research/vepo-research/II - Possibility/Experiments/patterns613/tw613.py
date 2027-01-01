from part613 import *
from ordinal_diagram import min_fill
V,C,D,L,N=inputs()
for exact in [True,False]:
 for lim in [4,40,400]:
    w=Work()
    Q,A=project(V,C,D,w,exact,lim)
    G=defaultdict(set)
    for r in Q:
        s=set(map(abs,r))
        for t in s:G[t].update(s-{t})
    O,H=min_fill(G,w)
    print(exact,lim,max(H),sum(h>20 for h in H),sum(h>15 for h in H),len(O),w['left'],dict(w))
