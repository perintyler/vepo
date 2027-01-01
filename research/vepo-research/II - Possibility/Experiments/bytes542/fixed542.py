from freq541 import *

def bit(x,i):
    if abs(i)==TRUE:return i>0
    return x[abs(i)]==(i>0)

def objective(F,N,x):
    return sum(b*(N-v if bit(x,r) and bit(x,i) else v) for p,t,r,i,b,v in F)

def reduce_cost(N,M,D,F,affine=True,approx=False):
    U=Counter({i:0 for i in M})
    rows=[]
    extra={}
    const=0
    def add(i,v):
        nonlocal const
        if i==TRUE or -TRUE<i<0:const+=v
        if abs(i)!=TRUE:U[abs(i)]+=v if i>0 else -v
    terms=defaultdict(Counter)
    for p,t,r,i,b,v in F:
        m=frequency(N,M,D,TRUE,r)*frequency(N,M,D,TRUE,i) if approx else v
        const+=b*m
        c=b*((N*N if approx else N)-2*m)
        if -TRUE in (r,i) or r==-i:continue
        if r==TRUE or i==r:add(i,c)
        elif i==TRUE:add(r,c)
        elif affine and not v:continue
        elif affine and not frequency(N,M,D,r,-i):add(r,c)
        elif affine and not frequency(N,M,D,-r,i):add(i,c)
        elif affine and not frequency(N,M,D,-r,-i):
            add(r,c)
            add(i,c)
            const-=c
        else:terms[r,abs(i)][i>0]+=c
    j=max(M)
    for (r,i),A in sorted(terms.items()):
        add(r,min(A[True],A[False]))
        if A[True]==A[False]:continue
        g=i if A[True]>A[False] else -i
        j+=1
        assert j<TRUE
        U[j]=abs(A[True]-A[False])
        extra[j]=(r,g)
        rows.extend([(-j,r),(-j,g),(j,-r,-g)])
    return const,U,rows,extra

def reduced_score(E,x):
    const,U,_,extra=E
    z=x.copy()
    for i,(r,g) in extra.items():z[i]=bit(x,r) and bit(x,g)
    return const+sum(v for i,v in U.items() if z[i])

def optimize(C,E,w):
    const,U,rows,extra=E
    H=max(map(abs,U.values()))
    loss,count,y=search(2*H,{i:H-v for i,v in U.items()},rows+C,w)
    if not count:return None,0,None
    assert loss%2==0
    x={i:v for i,v in y.items() if i not in extra}
    value=const+sum(min(0,v) for v in U.values())+loss//2
    assert value==reduced_score(E,x)
    return value,count,x

