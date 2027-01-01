from convex336 import *
from random import Random
r=Random(336);n=0
for j in range(100):
    V=set(range(3+j%6));G={i:{k for k in V if i<k and r.randrange(3)==0}for i in V}
    w=Work();_,up,dn=closure(G,w)
    for m in range(1,1<<len(V)):
        S={i for i in V if m>>i&1}
        H={i:G[i]|(S if i in S else set())for i in V}
        goal=hull(S,up,dn)
        rows=components(H,w)
        assert goal in [set(row)for row in rows] and len(rows)==len(V)-len(goal)+1
        n+=1
print(n)
