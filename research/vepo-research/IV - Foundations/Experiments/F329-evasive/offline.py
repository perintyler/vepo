from functools import cache
from itertools import product
used=0
def reserve(q):
    global used
    assert used+q<=1800000
    used+=q
def funcs(n,y=()):
    x=len(y)
    if x==1<<n:
        yield y
        return
    if not any(y[x^(1<<j)] for j in range(n) if x>>j&1):
        yield from funcs(n,y+(0,))
    yield from funcs(n,y+(1,))

def best(cost):
    reserve(3**n)
    @cache
    def solve(u,x):
        if u.bit_count()==1:
            if f[x]==f[x|u]:return 0,0,()
            return cost[x]+cost[x|u],(1<<x)|(1<<(x|u)),()
        choices=[]
        for j in bits:
            if not j&u:continue
            a,h,m=solve(u^j,x)
            b,k,l=solve(u^j,x|j)
            if u.bit_count()==2 and h|k:
                m=((u,x,j),)
            choices.append((a+b,h|k,m+l))
        return min(choices)
    return solve(N-1,0)

for n in range(2,5):
    N=1<<n
    bits=[1<<i for i in range(n)]
    evasive=zero=targets=0
    for f in funcs(n):
        if best([1]*N)[0]==0:continue
        evasive+=1
        top=sum(z*(-1)**x.bit_count() for x,z in enumerate(f))
        zero+=int(top==0)
        for i in bits:
            targets+=1
            cost=[1 if f[x]!=f[x^i] else N+1 for x in range(N)]
            a,S,faces=best(cost)
            assert a==S.bit_count()<=N
            u,x,j=faces[0]
            assert u==i|j and i!=j
            new=[z for z in (x,x|u,x|i,x|j) if f[z]!=f[z^j] and not (S>>z&1)]
            assert len(new)==1
            v,=new
            assert f[v]==f[v^i]
            w=[1 if S>>z&1 else N+1 for z in range(N)]
            w[v]=0
            d,B,_=best(w)
            assert d<a and B>>v&1
            w[v]=a-d
            assert best(w)[0]==a
            signs=[(-1)**((z&~i).bit_count()) for z in range(N)]
            vals=[best([4*N*c+s*h for c,h in zip(w,signs)])[0] for s in (-1,1)]
            assert sum(vals)<=8*N*a-2
    print(n,evasive,zero,targets)
print("units",used)

