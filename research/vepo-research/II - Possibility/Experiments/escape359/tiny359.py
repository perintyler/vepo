from escape359 import *
from random import Random
from itertools import combinations
def oracle(L,C,X,Y):
    good=[S for i in range(1<<len(L))if all(any((i>>(abs(t)-1)&1)==(t>0)for t in c)for c in C)for S in [frozenset(t for t in L if i>>(t-1)&1)]]
    for cost in range(len(L)+1):
        for h in combinations(set(L)-(X^Y),cost):
            U=(X^Y)|set(h)
            reach={X};stack=[X]
            while stack:
                S=stack.pop()
                if S==Y:return cost
                for T in good:
                    if T not in reach and (S^T)<=U and breadth(S^T,L)<=2:reach.add(T);stack.append(T)
r=Random(359);stats=Counter()
for i in range(170):
    L={j:{j}for j in range(1,4+i%5)}
    C=[]
    for _ in range(i%11):
        row=r.sample(sorted(L),r.randint(2,len(L)))
        split=r.randrange(1,len(row))
        C.append(tuple([-v for v in row[:split]]+row[split:]))
    good=[frozenset(t for t in L if j>>(t-1)&1)for j in range(1<<len(L))if all(any((j>>(abs(t)-1)&1)==(t>0)for t in c)for c in C)]
    X,Y=r.sample(good,2)
    ans=oracle(L,C,X,Y)
    n,path,hist=search(L,C,X,Y,{j:1 for j in L},Work(),limit=7)
    assert n==ans
    stats[n]+=1
print(stats)
L={i:{i}for i in range(1,6)}
for m in range(3):
    C=[(-1,2),(-2,3),(-3,1,*range(4,4+m))]
    X=frozenset();Y=frozenset([1,2,3])
    assert search(L,C,X,Y,{j:1 for j in L},Work())[0]==oracle(L,C,X,Y)==(1 if m else None)
    print(m,oracle(L,C,X,Y))
