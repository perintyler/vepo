from fractions import Fraction as F
from itertools import product
from math import comb as C
used=0
def reserve(n):
    global used
    assert used+n<=180000
    used+=n

def hyp(n,k,m,i):
    if i<0 or i>m or i>k or m-i>n-k: return F(0)
    return F(C(k,i)*C(n-k,m-i),C(n,m))

def triple(n,j,s):
    # X hits S exactly once. Of the shared s elements, h are hit.
    # Among T outside S, v are hit by X. Y samples j in X and n/2-j outside.
    m=n//2
    total=0
    for h,v in product(range(2),range(4-s)):
        u=h+v
        weight=hyp(3,s,1,h)*hyp(n-3,m-1,3-s,v)
        inner=sum(hyp(m,j,u,i)*hyp(m,m-j,3-u,1-i) for i in [0,1])
        total+=weight*inner
    return hyp(n,3,m,1)*total

def run(n):
    m=n//2
    p=F(m,n-1)
    target=F(n*n,n-1)
    J=range(m+1)
    x=[(4*j-n)**2 for j in J]
    mixtures=[]
    for i in J:
        if x[i]==target: mixtures.append((i,i,F(1)))
        for j in J:
            if x[i]<target<x[j]:
                mixtures.append((i,j,(x[j]-target)/(x[j]-x[i])))
    reserve(4*(len(mixtures)+8*(m+1))+len(J)**2)
    best=max(w*i+(1-w)*j for i,j,w in mixtures)
    worst=worst_union=0
    for s in range(max(0,6-n),4):
        table=[triple(n,j,s) for j in J]
        assert sum(hyp(n,m,m,j)*table[j] for j in J)==(3*p/4)**2
        for i,j,w in mixtures:
            joint=w*table[i]+(1-w)*table[j]
            worst=max(worst,joint)
            worst_union=max(worst_union,3*p/2-joint)
    assert worst<=p*p,(n,worst,p*p)
    assert worst_union<=2*p-p*p,(n,worst_union,2*p-p*p)
    if n<=16 or n in (32,64,78):
        print(n,best,worst/p**2,worst_union/(2*p-p*p),len(mixtures))
for n in range(4,80,2): run(n)
print('charged',used)
