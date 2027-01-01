from isolate339 import *
from random import Random
r=Random(339);n=m=0
for j in range(100):
    V=set(range(1,4+j%5));C=[]
    for _ in range(2+j%16):
        seq=r.sample(sorted(V),r.randint(2,len(V)))
        k=r.randint(1,len(seq)-1)
        C.append([-i for i in seq[:k]]+seq[k:])
    U,_=peel(V,C,Work())
    allstates=[{i for i in V if (q>>(i-1))&1}for q in range(1<<len(V))]
    good=[X for X in allstates if all(any((abs(i)in X)==(i>0)for i in row)for row in C)]
    for X in good:
        for Y in good:
            if len(X^Y)<2:continue
            n+=1
            if any(X^Z<X^Y for Z in good if X!=Z):continue
            assert X^Y<=U and isolated(X,Y,C)
            assert len(components(graphs(X,Y,C,Work())[1],Work()))==1
            m+=1
print(n,m)
C=[(-1,2),(-2,1),(-3,4),(-4,3)]
assert isolated(set(),{1,2,3,4},C)
