from fractions import Fraction as F
from itertools import product
from math import isqrt
used=0
def charge(n):
    global used
    assert used+n<=150000
    used+=n
# Repeated pair with correlation 1/2; common activation for a second type.
p=F(1,1000)
b=p+(1-p)/4
n=10**9
m=10**9
q=p/b
r=F(1,2)
both=p*p+p*(1-p)*r
mu=[n*(p-both),n*(p-both),n*both,m*q]
u=[n*p,n*p,m*q]
C=[[n*p*(1-p),n*p*(1-p)*r,0],
   [n*p*(1-p)*r,n*p*(1-p),0],[0,0,m*q*(1-q)]]
signal=2*n*p/((1-p)*(1+r))+m*q/(1-q)
w=F(99,100)/(1+signal)
center=[x/(1-w) for x in mu]
B=[[C[i][j]/(1-w)-w*u[i]*u[j]/(1-w)**2 for j in range(3)] for i in range(3)]
# lift through singleton columns plus kernel (-1,-1,1,0)
idx=[0,1,0,2]
k=[-1,-1,1,0]
H=[[(B[idx[i]][idx[j]] if i!=2 and j!=2 else F(0))+10**6*k[i]*k[j]-int(i==j)
    for j in range(4)] for i in range(4)]
atoms=[]
for i in range(4):
    charge(100)
    d=H[i][i]
    assert d>0
    col=[row[i]/d for row in H]
    z=isqrt(int(4*d))+1
    for sign in (-1,1):
        atoms.append((d/(2*z*z),[a+sign*z*x for a,x in zip(center,col)]))
    H=[[H[j][l]-d*col[j]*col[l] for l in range(4)] for j in range(4)]
assert not any(map(any,H))
atoms.append((1-sum(v for v,_ in atoms),center))
assert atoms[-1][0]>=0
noise=[F(0) for _ in range(4)]
rounded=[]
for prob,x in atoms:
    lo=[int(t) for t in x]
    delta=[a-d for a,d in zip(x,lo)]
    for i,d in enumerate(delta):noise[i]+=prob*d*(1-d)
    for bits in product([0,1],repeat=4):
        charge(10)
        mass=prob
        for d,h in zip(delta,bits):mass*=d if h else 1-d
        if mass:rounded.append((mass,[v+h for v,h in zip(lo,bits)]))
shift=[]
for i,v in enumerate(noise):
    for sign in (-1,1):
        shift.append(((1-v)/8,[sign*2*int(i==j) for j in range(4)]))
shift.append((1-sum(v for v,_ in shift),[0]*4))
assert shift[-1][0]>=0
M=[F(0)]*4
second=[[F(0)]*3 for _ in range(3)]
total=w
for (a,s),(d,e) in product(rounded,shift):
    charge(25)
    h=[x+y for x,y in zip(s,e)]
    assert min(h)>0 and sum(h[:3])<=n and h[3]<=m
    hit=[h[0]+h[2],h[1]+h[2],h[3]]
    z=a*d*(1-w)
    total+=z
    for i in range(4):M[i]+=z*h[i]
    for i in range(3):
        for j in range(3):
            second[i][j]+=z*hit[i]*hit[j]
assert total==1 and M==mu
assert all(second[i][j]==C[i][j]+u[i]*u[j] for i in range(3) for j in range(3))
assert (second[0][1]-M[2])/(n*(n-1))==p*p
assert second[1][2]/(n*m)==p*q
print('support entries',1+len(rounded)*len(shift),'zero',w,'fraction',w*(1+signal))
from math import log
for j in range(1025):
    charge(15)
    x=F(j,1024)
    for N in (4,16,64):
        a=int(x*N)
        lo=F(a,N)
        hi=min(F(1),lo+F(1,N))
        u=x*N-a
        assert (1-u)*lo+u*hi==x
        cost=lambda s:log(8/(1+7*float(s)))
        assert (1-u)*cost(lo)+u*cost(hi)<=(1+7/N)*cost(x)+1e-12
print('charged',used)
