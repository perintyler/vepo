from cuts340 import *
from random import Random
r=Random(340)
def check(V,C):
    parts=regions(V,C,Work())
    valid=[{i for i in V if q>>(i-1)&1}for q in range(1<<len(V))]
    good=[X for X in valid if all(any((abs(i) in X)==(i>0)for i in row)for row in C)]
    cnt=0
    for X in good:
        for Y in good:
            if len(X^Y)<2 or any(X^Z<X^Y for Z in good if X!=Z):continue
            assert sum(X^Y<=P for P in parts)==1
            cnt+=1
    return cnt
n=0
for j in range(100):
    V=set(range(1,4+j%5));C=[]
    for _ in range(j%15+2):
        X=r.sample(sorted(V),r.randint(2,len(V)))
        h=r.randint(1,len(X)-1)
        C.append(X[:h]+[-v for v in X[h:]])
    n+=check(V,C)
print("pairs",n)
for m in range(2,8):
    V=set(range(1,m+1));C=[(-i,1+i%m)for i in V]
    assert check(V,C)==2
    assert regions(V,C,Work())==[V]
print("cycles",6)
