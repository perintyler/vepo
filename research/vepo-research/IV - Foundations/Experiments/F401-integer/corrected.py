from fractions import Fraction as F
from itertools import product
from math import ceil
units=0
def charge(k):
    global units
    assert units+k<=375000
    units+=k
h=F(1,20)
T=[F(i,5) for i in range(1,5)]
def menu(z,d,fixed):
    S=sum(z)
    if S==0:return F(1,2),[(0,0)],3*d
    s=(2*d+h/(2*(L if fixed else S)))/2
    w=[4*s*x/h for x in z]
    left=sum(x*y for x,y in zip(w,T))
    right=sum(x*(1-y) for x,y in zip(w,T))
    p=(right+2-left)/4
    u=[]
    a,b=left,0
    u.append((a/(2*(1-p)),0))
    for x,y in zip(w,T):
        if x:
            a-=x*y
            b+=x*(1-y)
            u.append((a/(2*(1-p)),b/(2*p)))
    assert all(0<=x<=1 and 0<=y<=1 for x,y in u)
    return p,u,s
for ratio in (F(1,2),F(1),F(2),F(201,100),F(5),F(11,2),F(8)):
    d=h/(4*ratio)
    L=ceil(ratio)-1
    count=0
    for z in product(range(L+1),repeat=len(T)):
        charge(1)
        if sum(z)>L:continue
        for fixed in (True,False):
         p,u,s=menu(z,d,fixed)
         total=0
         charge(4*(8+3*len(u)))
         assert len(u)==1+sum(x!=0 for x in z)
         def f(x):return max(2*((1-p)*(1-x)*a+p*x*b) for a,b in u)
         for x,j in zip(T,z):
             y=(f(x-h)+f(x+h)-2*f(x))/4
             assert y==s*j
             assert all(round((y+e)/s)==j for e in (-d,0,d))
             k=max(0,ceil(y/(2*d))-1)
             if fixed:assert k==j
             total+=k
         assert total<=L
        count+=1
    if ratio.denominator==1:assert h/2-2*d*L==2*d
    print(ratio,L,count)
print('with replay',2*units)
