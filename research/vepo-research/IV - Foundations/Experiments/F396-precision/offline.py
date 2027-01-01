from fractions import Fraction as F

units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def trans(M):return list(map(list,zip(*M)))
def dot(x,y):return sum(i*j for i,j in zip(x,y))
def mul(M,N):return [[dot(x,y) for y in trans(N)] for x in M]
def elim(M,w):
    a=[list(map(F,r)) for r in M]
    rank=0
    charge(len(a)*len(a[0])*w)
    for j in range(w):
        l=next((i for i in range(rank,len(a)) if a[i][j]),None)
        if l is None:continue
        a[l],a[rank]=a[rank],a[l]
        a[rank]=[x/a[rank][j] for x in a[rank]]
        for i in range(len(a)):
            if i!=rank and a[i][j]:
                a[i]=[x-y*a[i][j] for x,y in zip(a[i],a[rank])]
        rank+=1
    return rank,a
def tuples(L):return tuple(map(tuple,L))
for n in range(3,7):
    I=list(range(n))
    t=F(1,2*n*(n+1))
    def make(s):
        charge(20*n**3)
        U=[[0 if i==j else 1 if j==(i+1)%n else
            1-F(2+(s+i+j)%3,100000*n) for j in I] for i in I]
        rank,C=elim([a+[2-int(i==j) for j in I] for i,a in enumerate(trans(U))],n)
        assert rank==n
        C=[r[n:] for r in C]
        for row in C:row.append(sum(row)/n)
        assert min(map(min,C))>0
        K=[[F(int(i!=j),n-1 if i<n else n) for j in I] for i in range(n+1)]
        B=[[x/sum(row) for x in row] for row in C]
        return [ [row for i,row in enumerate(trans(B)) if i!=j] for j in I]
    W,V=make(0),make(1)
    ratios=[1+F(2*i-n+1,10**6) for i in I]
    assert sum(ratios)==n
    def norm(M):return max(sum(map(abs,r)) for r in M)
    products=[]
    for j in I:
        rank,E=elim([row+[int(i==k) for k in I] for i,row in enumerate(W[j])],n)
        assert rank==n
        inv=norm([row[n:] for row in E])
        def diff(M):return norm([[y*h-x for x,y,h in zip(a,b,ratios)] for a,b in zip(W[j],M)])
        products.append(inv*diff(V[j]))
        assert inv*diff(V[(j+1)%n])>1
    assert max(products)<F(1,2)
    print(n,'max perturbation product',float(max(products)))
# Explicit slope gaps for different numbers of level blocks.
for h in (2,4,16,64):
    M=64
    R=4*M*M
    l=[F(1,R**i) for i in range(h)]
    slopes=[(-j,-sum(l[j:-1])/F(2*M)) for j in range(h)]
    charge(h*h*4)
    for j in range(h):
        for z in (l[j]/M,l[j]*M):
            values=[a*z+b for a,b in slopes]
            assert values[j]-max(values[:j]+values[j+1:])>=l[-1]/(2*M)
    tau=l[-1]**2/(4*3*M*M)
    eps=F(1,1024)
    bound=tau*eps/(8*(h+3))
    bits=1
    while F(2,2**bits)>=bound:bits+=1
    print(h,'blocks',h*h,'bits',bits)
print('with replay',2*units)
