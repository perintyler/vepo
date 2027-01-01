from math import comb,log
used=0
def charge(k=1):
    global used
    assert used+k<=870000
    used+=k
def policy(n,x,seed,reserve=0):
    free=(1<<n)-1
    active=0
    while free.bit_count()>1:
        charge()
        a=(seed+active+free)%free.bit_count()
        b=free
        for _ in range(a):b&=b-1
        query=b&-b
        free^=query
        if query!=reserve:active|=x&query
    return free,active
for n in range(2,9):
    for seed in (0,1,5):
        size=[0]*n
        for x in range(1<<n):
            j,t=policy(n,x,seed)
            size[t.bit_count()]+=1
            paths=[policy(n,x,seed,1<<i) for i in range(n)]
            for r in range(n):
                charge(n)
                losses=0
                for i,(u,y) in enumerate(paths):
                    b=1<<i
                    assert y==x&~(u|b)
                    if b!=u:
                        y|=x&(u if y.bit_count()>=r else b)
                    losses+=y.bit_count()==r
                if x.bit_count()==r:
                    if t.bit_count()==r:assert losses>=n-r
                    else:assert losses<=r
                elif x.bit_count()==r+1:assert losses<=r+1
                else:assert losses==0
        assert size==[2*comb(n-1,r) for r in range(n)]
    print("reserve",n,used)

def C(n,r):
    return comb(n,r) if 0<=r<=n else 0
ratios=[]
for n in range(3,44):
    for r in range(1,(n-1)//2+1):
        c=C(n-1,r)
        h=C(n-1,r-1)
        M=C(n,r+1)
        L=n/(r+1)
        charge(n*r)
        sizes=[(k,C(n-k-1,r-2) if r>=2 else int(k==n)) for k in range(2,n+1)]
        assert sum((k-1)*z for k,z in sizes)==c
        assert sum(z for k,z in sizes)==C(n-2,r-1)
        tree_log=sum(z*(k-2)*log(k) for k,z in sizes)
        assert tree_log>=.49999*c*log(L)
        pref=sum(log(n-d)*sum(C(d,j) for j in range(r-1)) for d in range(n-2))
        if r<=n//3:
            ratios.append(pref/(h*log(n/r)))
        radius=c//1000
        ball=sum(C(c,d)*C(M-c,d) for d in range(radius+1)) if c<=5000 else None
        if ball is not None:assert log(ball)<.2*c*log(L)
print("max prefix ratio",round(max(ratios),6))
print("units",used)

