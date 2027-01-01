from discover343 import *
from random import Random
import io,contextlib
r=Random(343)
counts=Counter()
for j in range(120):
    V=set(range(1,4+j%5));C=[]
    L={i:{2*i,2*i+1}for i in V}
    for _ in range(j%16+2):
        seq=r.sample(sorted(V),r.randint(2,len(V)))
        k=r.randint(1,len(seq)-1)
        C.append(tuple([-i for i in seq[:k]]+seq[k:]))
    with contextlib.redirect_stdout(io.StringIO()):
        U,T=search(V,C,L)
    models=[{i for i in V if m>>(i-1)&1}for m in range(1<<len(V))]
    good=[X for X in models if all(any((abs(i)in X)==(i>0)for i in c)for c in C)]
    hints=list(T)+[{v}for v in V]
    counts["completed"]+=files(U,L)<=8
    for X in good:
        for Y in good:
            D=X^Y
            if files(D,L)<=8:continue
            counts["wide"]+=1
            if not any(t&D and ((X^(D&t))in good or (Y^(D&t))in good)for t in hints):
                assert D<=U
                counts["stuck"]+=1
print(counts)
V=set(range(1,7));L={i:{2*i,2*i+1}for i in V}
U,T=search(V,[(-i,i%6+1)for i in V],L)
assert U==V
