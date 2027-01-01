from fractions import Fraction as F
from math import comb
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def vector(t,j,d):
    # Coefficients of (1+x)^j (1-x)^(t-j)
    charge(d*(d+2))
    c=[1,2*j-t]
    for i in range(1,2*d):
        n=(2*j-t)*c[i]+(i-1-t)*c[i-1]
        assert n%(i+1)==0
        c.append(n//(i+1))
    return c[2::2]

def solve(A):
    n=len(A)
    charge(n**3+n*n)
    v=[list(r[1:])+[-r[0]] for r in A[1:]]
    for i in range(n-1):
        p=v[i][i]
        assert p>0
        v[i]=[x/p for x in v[i]]
        for j in range(n-1):
            if i!=j:
                v[j]=[x-v[j][i]*y for x,y in zip(v[j],v[i])]
    return [F(1)]+[r[-1] for r in v]

def run(h,steps):
    d=h//2
    nodes=[(t,j) for t in range(h,0,-1) for j in range(t+1)]
    phi={(t,j):vector(t,j,d) for t,j in nodes}
    def gram(stop):
        if stop in cache:return cache[stop]
        charge(len(nodes)*(2+d*d))
        reach={(1,0):1,(1,1):1}
        A=[[0]*d for i in range(d)]
        cost=0
        for t,j in reversed(nodes):
            count=reach.get((t,j),0)
            if not count:continue
            if t==h or (t,j) in stop:
                m=count<<(h-t)
                cost+=m*t
                for i,x in enumerate(phi[t,j]):
                    for l,y in enumerate(phi[t,j]):A[i][l]+=m*x*y
            else:
                for b in (0,1):
                    arg=t+1,j+b
                    reach[arg]=reach.get(arg,0)+count
        cache[stop]=[[F(x,cost) for x in row] for row in A]
        return cache[stop]
    cache={}
    M=gram(frozenset())
    lo=F(0)
    hi=F(10**9)
    for step in range(steps):
        y=solve(M)
        charge(d*d*3+len(nodes)*d)
        val=sum(x*z for x,z in zip(M[0],y))
        lo=max(lo,val)
        R={u:sum(x*z for x,z in zip(phi[u],y))**2 for u in nodes}
        price=val
        while True:
            charge(len(nodes))
            best={}
            stop=set()
            for t,j in nodes:
                mass=1<<(h-t)
                take=(mass*R[t,j],mass*t)
                if t<h:
                    go=tuple(a+b for a,b in zip(best[t+1,j],best[t+1,j+1]))
                    if go[0]-take[0]>price*(go[1]-take[1]):
                        best[t,j]=go
                        continue
                    stop.add((t,j))
                best[t,j]=take
            a,b=(x+z for x,z in zip(best[1,0],best[1,1]))
            assert a>=price*b
            if a==price*b:break
            price=a/b
        hi=min(hi,price)
        assert lo<=hi
        if lo==hi:break
        response=gram(frozenset(stop))
        M=[[(step*x+x+2*z)/(step+3) for x,z in zip(row,row2)] for row,row2 in zip(M,response)]
    print(h,step+1,len(cache),round(float(lo),9),round(float(hi),9),
          round(float(hi/lo-1),6))
    if h==4:assert (F(9,2)-hi)**2<=8<=(F(9,2)-lo)**2
    assert lo>=F(h-1,2)

for args in ((3,5),(4,64),(6,64),(8,64),(12,64),(16,48)):
    run(*args)
print('charged incl replay',2*used)
