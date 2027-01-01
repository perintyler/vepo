from unit342 import *
from random import Random
r=Random(342);tested=0
for j in range(100):
    V=set(range(1,4+j%4));C=[]
    for _ in range(j%16+2):
        seq=r.sample(sorted(V),r.randint(2,len(V)))
        k=r.randint(1,len(seq)-1)
        C.append([-i for i in seq[:k]]+seq[k:])
    models=[{i for i in V if m>>(i-1)&1}for m in range(1<<len(V))]
    good=[X for X in models if all(any((abs(i)in X)==(i>0)for i in c)for c in C)]
    hints=[rng for rng in models if len(rng)==2]
    w=Work()
    n,rows=problem(V,C,V,hints,w)
    d,bad=propagate(rows,seeds(n,V),w)
    for X in good:
        for Y in good:
            D=X^Y
            if len(D)<=2 or any(X^Z<D for Z in good if Z!=X):continue
            for v in Y-X:
                assert not (bad>>v)&1
                for u in V:
                    for lit,is_true in [(u,u in X),(u+n,u in Y),(u+2*n,u in D)]:
                        assert not (d[-lit if is_true else lit]>>v)&1
            tested+=1
print(tested)
