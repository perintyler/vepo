from fractions import Fraction as F
from itertools import product
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def tv(x,y):
    return sum(abs(i-j) for i,j in zip(x,y))/2
def row(n,j,p):
    return tuple((1-p)/n+p*(i==j) for i in range(n))
def test(n,m):
    p,q=F(1,2),F(1,8)
    labels=[*product(range(n-1),range(m)),(n-1,None)]
    d=len(labels)
    charge((d+1)**2*(m+3)*n+4*d*m*n)
    U=row(n,None,F(0))
    V=row(m,None,F(0))
    A=[row(n,i,p) for i,j in labels]
    B=[row(m,j,q) if j!=None else V for i,j in labels]
    def value(C):
        return sum(max(sum(x[t] for x,(a,b) in zip(C,labels) if a==i)/
                       (n*(m if i<n-1 else 1)) for i in range(n))
                   for t in range(len(C[0])))
    gap=p*(1-F(1,n))
    assert value(A)-value(B)==gap==max(tv(x,U) for x in A)
    assert max(tv(y,V) for y in B)<gap
    assert all(tv(x,x)==0 for x in A+B)
    for r,s in labels:
        H=[[F(1) for _ in range(n-1)] for _ in range(m)]
        if s!=None:
            for j in range(m):
                H[j][r]=1-n*(int(j==s)*m-(1-q))/q
        for h in H:h.append(-sum(h))
        t=p/(2*n*max(abs(x) for h in H for x in h))
        K=[[u+t*z for u,z in zip(U,h)] for h in H]
        assert all(sum(h)==1 and min(h)>0 for h in K)
        for label,x,y in zip(labels,A,B):
            if label==(r,s):continue
            sim=[sum(w*h[i] for w,h in zip(y,K)) for i in range(n)]
            assert tv(x,sim)==gap-t
    print(n,m,d,gap)
for n,m in product(range(2,7),range(1,7)):test(n,m)
print('with replay',2*units)
