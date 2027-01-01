from inject326 import *
from random import Random
r=Random(326)
w=Work();counts=Counter()
for j in range(500):
    S=[(i*r.choice([-1,0,1]),b''.join(r.choice([b'a\n',b'b\n',b'\n'])for _ in range(r.randint(1,3)))) for i in range(1,2+j%9)]
    G=[g for g,b in S if g]
    distinct={b''.join(b for g,b in S if not g or (m>>G.index(g)&1))for m in range(1<<len(G))}
    d=rank(S,w);dup=len(distinct)!=1<<len(G)
    assert (not dup or d>0) and dup==(collide(S,w)!=None)
    counts[bool(d),dup]+=1
print(counts,w)
