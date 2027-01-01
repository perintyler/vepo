from itertools import combinations,product
from fractions import Fraction as F
from experiment_gap import experiment_gap
units=0
def charge(k):
    global units
    assert units+k<=730000
    units+=k
T=tuple(tuple(F(x,10) for x in row) for row in ((7,2,1),(1,6,3),(4,1,5)))
A=tuple(tuple((1-x)/2 for x in row) for row in T)
U=tuple((F(1),) for _ in T)
def value(M,menu,p):
    return sum(max(sum(x*u*w for x,u,w in zip(col,action,p)) for action in menu) for col in zip(*M))
def cross(x,y):
    return tuple(x[j-2]*y[j-1]-x[j-1]*y[j-2] for j in range(3))
def prices(menu):
    normals=[(1,0,0),(0,1,0),(0,0,1)]
    for a,b in combinations(menu,2):
        for col in (*zip(*T),(1,1,1)):
            normals.append(tuple(x*(i-j) for x,i,j in zip(col,a,b)))
    for n,m in combinations(normals,2):
        charge(10)
        p=cross(n,m)
        if sum(p):
            p=tuple(F(x,sum(p)) for x in p)
            if min(p)>=0:yield p
q=F(0)
count=0
for size in (1,2,3):
    for menu in combinations(product((0,1),repeat=3),size):
        if any(all(x<=y for x,y in zip(a,b)) or all(x>=y for x,y in zip(a,b))
               for a,b in combinations(menu,2)):continue
        count+=1
        for p in set(prices(menu)):
            charge(24*size)
            a,b,c=[value(M,menu,p) for M in (A,T,U)]
            assert c<=a<=b
            if b>c and (a-c)/(b-c)>q:
                q=(a-c)/(b-c)
                witness=menu,p
print('menus',count,'q',q,witness)
assert 0<q<1
B=tuple(tuple(q*x for x in row)+(1-q,) for row in T)
charge(3000)
for X,Y in ((A,B),(B,B),(A,T)):
    g=experiment_gap(X,Y)
    print(g.loss,g.pivots)
    if Y==B and X==A:
        assert g.loss>0
        print(g.prior,g.rewards)
    else:assert g.loss==0
print('with replay',2*units)
