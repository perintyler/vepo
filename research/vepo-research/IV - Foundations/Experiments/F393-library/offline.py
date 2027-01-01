from itertools import combinations,product,permutations
from fractions import Fraction as F
from experiment_gap import experiment_gap
units=0
def charge(k):
    global units
    assert units+k<=800000
    units+=k
def cross(x,y):
    return tuple(x[j-2]*y[j-1]-x[j-1]*y[j-2] for j in range(3))
def check(T,h):
    L=sum(T[0])
    assert all(sum(x)==L for x in T)
    cols=list(zip(*T))
    neg=[tuple(L-x for x in c) for c in cols]
    u=(L,)*3
    ratios=[x for x in product(range(h+1),repeat=3) if min(x)==0 and max(x)==h]
    q=F(0)
    count=0
    for m in product(ratios,repeat=3):
        menu=tuple(zip(*m))
        if menu!=tuple(sorted(menu)):continue
        count+=1
        normals=[(1,0,0),(0,1,0),(0,0,1)]
        for a,b in combinations(menu,2):
            for col in cols+[u]:
                normals.append(tuple(x*(i-j) for x,i,j in zip(col,a,b)))
        charge(105)
        verts=set()
        for x,y in combinations(normals,2):
            p=cross(x,y)
            if max(p)<=0:p=tuple(-i for i in p)
            if min(p)>=0 and max(p)>0:verts.add(p)
        for p in verts:
            charge(21)
            def val(c):
                return max(sum(i*j*k for i,j,k in zip(a,p,c)) for a in menu)
            b=sum(map(val,cols))
            a=sum(map(val,neg))
            c=val(u)
            assert 2*c<=a<=2*b
            if b>c:q=max(q,F(a-2*c,2*(b-c)))
    print(h,count,q)
    return q
assert check(((7,2,1),(1,6,3),(4,1,5)),1)==F(4,7)
T=((17,2,1),(3,12,5),(6,3,11))
q=check(T,2)
assert 0<q<1
A=tuple(tuple(F(20-x,40) for x in row) for row in T)
B=tuple(tuple(q*x/20 for x in row)+(1-q,) for row in T)
charge(2000)
assert experiment_gap(B,B).loss==0
g=experiment_gap(A,B)
print(g.loss,g.prior,g.rewards)
assert g.loss>0
print('with replay',2*units)
