from principal import *
def table(f,hi,L,w):
    indexes={b:1<<i for i,b in enumerate(bits(hi))}
    def idx(x):return sum(indexes[b] for b in bits(x&hi))
    n=hi.bit_count()
    assert n<=18
    size=1<<n
    w['cells']+=size
    w['zeta']+=size*n
    assert w['cells']<=4000000 and w['zeta']<=32000000
    a=[0]*size
    b=[0]*size
    for m,v in f.old.items():a[idx(m)]+=v
    for m,v in f.new.items():
        if not m&~hi:b[idx(m)]+=v
    for j in bits(size-1):
        for i in range(size):
            if i&j:
                a[i]+=a[i^j]
                b[i]+=b[i^j]
    INF=10**12
    dp=[0]+[INF]*(size-1)
    pred=[0]*size
    for i in range(1,size):
        cost=f.total-a[(size-1)^i]-b[i]
        if cost<=L:
            w['steps']+=i.bit_count()
            dp[i],pred[i]=min((dp[i^j]+cost,j) for j in bits(i))
    assert w['steps']<=32000000
    def query(x):
        y=idx(x)
        score=dp[y]
        if score>=INF:return INF,[]
        path=[]
        while y:
            j=pred[y]
            path.append(list(indexes)[j.bit_length()-1])
            y^=j
        return score,path[::-1]
    return query
def solve(tag):
    f,_,L=get(tag)
    w=Counter()
    best=(10**12,[])
    for b,rel,c in boundary(f,plan(tag),L,Counter()):
        lo,avoid,*_=rel
        X=f.U^avoid
        Y=f.U^(lo|b)
        assert sum(c)==1<<(X^lo).bit_count()
        if max(X.bit_count(),Y.bit_count())>18:return 'skipped',X.bit_count(),Y.bit_count()
        l,r=[table(g,hi,L,w) for g,hi in zip(orientations(f),(X,Y))]
        s=X^lo
        while True:
            u,p=l(lo|s)
            v,q=r(Y^s)
            best=min(best,(u+v,p+[b]+q[::-1]))
            if not s:break
            s=(s-1)&(X^lo)
    score,p=best
    assert len(p)==f.n
    values=list(map(f.cost,accumulate(p,or_)))
    assert max(values)==L and sum(values)==score
    return score,[i.bit_length() for i in p],w
if __name__=='__main__':
    for tag in cases:
        if tag not in tags:print(tag,solve(tag),flush=True)
