import sys, math
from fractions import Fraction as F
print(sys.version)
states=evals=0
def saddle(B,A):
    global evals
    if A==0: return 1,None
    lo,hi=0.,1.
    for _ in range(52):
        p=(lo+hi)/2
        # envelope peak on neighboring integers using natural log
        k=math.floor(B-1/math.log1p(-p))
        top,m=max(((j/B-1)*(1-p)**j,j) for j in (k,k+1) if j>B)
        evals+=2
        if top>A*p: lo=p
        else: hi=p
    assert abs(top-A*p)<1e-10
    for j in range(1,6*B+1):
        extra=((B/j-1)*(1-(1-p)**j) if j<=B else (j/B-1)*(1-p)**j)
        assert extra<=A*p+1e-10
        evals+=1
    return p,m
def optimum(B,A,m,n,L):
    global states
    states+=(n+1)*(L+1)
    assert states<=2000000
    row=[F(0)]*(n+1)
    for l in range(1,L+1):
        new=[F(0)]
        for i in range(1,n+1):
            new.append(min(F((m-B)*l),(i*(A+new[-1])+m*l*row[i])/(i+m*l)))
        row=new
    return row[-1]
for B in [1,2,3,5,10,20,100,1000,10000]:
    for A in [B,B-1]:
        p,m=saddle(B,A)
        print("B A p heavy ratio",B,A,p,m,1+A*p)
        if not m or B>10: continue
        for L in [1,8,32,64]:
            n=max(1,round(L*m*(m-B)*(1-p)**(m-1)/A))
            opt=n+B*L
            val=optimum(B,A,m,n,L)
            fixed=n*A*p+(m-B)*L*(1-p)**m
            assert float(val)<=fixed+1e-9
            print("n L adaptiveRatio fixedRatio absoluteGap",n,L,1+float(val)/opt,1+fixed/opt,fixed-float(val))
        for n,L in [(0,5),(5,0),(100,1),(1,100)]:
            assert float(optimum(B,A,m,n,L))<=min(A*n,(m-B)*L)
assert evals<=1000000
c=.5
for _ in range(40): c=math.exp(-(1+c)/2)
print('limiting excess',c,'states',states,'scalar checks',evals)
