from itertools import combinations_with_replacement,product
from functools import cache
from math import prod
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
@cache
def exact(C,Q):
    if not Q or not C:return 1
    choices=[]
    for i,x in enumerate(C):
        charge(1)
        R=C[:i]+C[i+1:]
        T=tuple(sorted(R+(x-1,))) if x>1 else R
        choices.append(exact(R,Q-1)+exact(T,Q-1))
    assert len(set(choices))==1
    return max(choices)
def formula(C,Q):
    a=[1]
    for c in C:
        b=[0]*(len(a)+c)
        for i,x in enumerate(a):
            for j in range(1,c+1):b[i+j]+=x*(1+(j==c))
        a=b
    scale=1<<sum(C)
    z=sum(x*(scale>>max(0,j-Q)) for j,x in enumerate(a))
    assert z%scale==0
    return z//scale
cases=alloc=neutral=0
for d in range(1,5):
    for C in combinations_with_replacement(range(1,5),d):
        for Q in range(1,sum(C)+1):
            charge(1)
            cases+=1
            S=exact(C,Q)
            assert S==formula(C,Q)
            for X in product(*(range(c+1) for c in C)):
                b=sum(X)
                if not 0<b<=Q:continue
                charge(prod(1+int(x>0) for x in X)+1)
                A=0
                for hits in product(*(range(1+int(x>0)) for x in X)):
                    R=tuple(sorted(c-x for c,x,h in zip(C,X,hits) if not h and c>x))
                    A+=prod(x for x,h in zip(X,hits) if h)*exact(R,Q-b)
                pred=all(x<2 or c-x>=sum(C)-Q for c,x in zip(C,X))
                assert pred==(S==A),(C,Q,X,S,A)
                assert b!=2 or S==max(S,A)
                alloc+=1
                neutral+=pred
print('cases',cases,'batch checks',alloc,neutral,'units with replay',2*units)
