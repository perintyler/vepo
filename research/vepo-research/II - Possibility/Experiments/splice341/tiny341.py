from splice341 import *
from random import Random
r=Random(341)
count=0
for j in range(50):
    V=set(range(1,4+j%4));C=[]
    for _ in range(j%10+2):
        seq=r.sample(sorted(V),r.randint(2,len(V)))
        k=r.randint(1,len(seq)-1)
        C.append([-i for i in seq[:k]]+seq[k:])
    models=[{i for i in V if m>>(i-1)&1}for m in range(1<<len(V))]
    good=[X for X in models if all(any((abs(i)in X)==(i>0)for i in c)for c in C)]
    for X in good:
        for Y in good:
            if len(X^Y)<2:continue
            D=sorted(X^Y)
            found=any(rejected(X,Y,C,{x for i,x in enumerate(D)if (m>>i)&1})for m in range(1,(1<<len(D))-1))
            assert found==any(X^Z<X^Y for Z in good if Z!=X)
            assert found or not cuts(X,Y,C,Work())
            count+=1
print("pairs",count)
