from fractions import Fraction as Q
from itertools import product
from math import asin,cos,log,pi,prod
units=4**3*2*2000+50*40
assert units<=500000
def mat(f):
    return [[f(i,j) for j in range(3)] for i in range(3)]
def mul(a,b):
    return mat(lambda i,j: sum(a[i][l]*b[l][j] for l in range(3)))
def trace(a):
    return sum(a[i][i] for i in range(3))
def quad(a,v):
    return sum(a[i][j]*v[i]*v[j] for i in range(3) for j in range(3))
def inv(a):
    c=[x+[Q(i==j) for j in range(3)] for i,x in enumerate(a)]
    det=1
    for i in range(3):
        q=c[i][i]
        assert q>0
        det*=q
        c[i]=[x/q for x in c[i]]
        for j in range(3):
            if i!=j:
                c[j]=[x-c[j][i]*y for x,y in zip(c[j],c[i])]
    return det,[row[3:] for row in c]
for x in product((-2,-1,1,2),repeat=3):
    idx=[0,1 if x[0]>0 else 8]
    idx.append(9 if x[1]>0 else 9-idx[1])
    t=Q(2,125)
    def entry(i,j,sg):
        if i==j:
            return Q(1)
        e=int(idx[i]//8==idx[j]//8)+int(idx[i]%8==idx[j]%8)
        return t*(Q(5**e,4)+sg*(-1)**e)
    for sign in (1,-1):
        p=mat(lambda i,j: entry(i,j,sign))
        q=mat(lambda i,j: entry(i,j,-sign))
        dp,u=inv(p)
        dq,v=inv(q)
        D=mat(lambda i,j:q[i][j]-p[i][j])
        ud=mul(u,D)
        udU=mul(ud,u)
        rem=mul(mul(ud,v),mul(D,u))
        assert mat(lambda i,j:v[i][j]-u[i][j]+udU[i][j])==rem
        assert quad(rem,x)>=0 and log(dq/dp)<=float(trace(ud))+1e-14
for d in range(1,51):
    t=.1*(.4**d)
    # smallest angular increment occurs around zero
    for h in (1,d):
        a=t*2.5**d/5**h
        assert 2*asin(t/cos((asin(a+t)+asin(a-t))/2))>=1.99*t
    W=4**d/(1+3**d)
    gap=4*t*W*(1-8**(-d))/pi
    if d in (1,4,8,16,32,50):
        print(d,round(gap*(1+3**d),5))
print("units",units)
