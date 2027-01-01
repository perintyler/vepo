def formula(n,d,f):
    m=(1<<n)-1
    a,b=f&m,f>>n
    def scores():
        for l in range(n+1):
            for u in range(l,n+1):
                z=(1<<u)-(1<<l)
                if (a&z).bit_count()>d or (b&z).bit_count()>d:continue
                if z and (a>>(u-1)&1 or b>>l&1):continue
                yield u-l+(a&((1<<l)-1)).bit_count()+(b>>u).bit_count()
    return n+max(scores())

def capacity(c,d):
    return 3*c+2*sum(range(c-d-1,0,-d-1))
def build(c,d):
    n=f=0
    B=[]
    for j in range(c,0,-1):
        if j%(d+1)==0:n+=c-j
        B.append(n)
        n+=1
    n=n*2+c
    for i in B:
        f|=(1<<(n+i))|(1<<(n-i-1))
    return n,f
def ds(n):return range(n+1 if n<6 else 3)
cases=[(c,d) for c in range(1,13) for d in range(c+1)]
units=sum(4**n*len(ds(n))*(n+1)*(n+2)//2 for n in range(1,7))
units+=sum((capacity(c,d)+1)*(capacity(c,d)+2)//2 for c,d in cases)
assert units<=750000,units
for n in range(1,7):
    prizes=[]
    for d in ds(n):
        best=min(formula(n,d,f) for f in range(4**n))-n
        assert capacity(best-1,d)<n<=capacity(best,d)
        prizes.append(best)
    print(n,prizes)
for c,d in cases:
    n,f=build(c,d)
    assert capacity(c,d)==n and formula(n,d,f)==n+c
print("capacity",[[capacity(c,d) for d in range(6)] for c in range(2,9)])
print("units",units)
