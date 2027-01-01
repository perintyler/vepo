from functools import cache
from fractions import Fraction as Q
from itertools import product
from insurance import plan
used=0
def charge(k=1):
    global used
    assert used+k<=850000
    used+=k

def tables(w,i):
    return tuple(None if i==j else tuple(w[x]+w[x|j] for x in range(N) if x&j==0) for j in bits)
def endpoints(w,i):
    sign=[(-1)**((x&~i).bit_count()) for x in range(len(w))]
    def bound(t,s):
        return min(w[x] for x,a in enumerate(sign) if (x&i)==t and a==s)
    return tuple(tuple(v+u*s*bound(x&i,-u) for x,(v,s) in enumerate(zip(w,sign))) for u in (-1,1))

def funcs(n,y=()):
    x=len(y)
    if x==1<<n:
        yield y
        return
    if not any(y[x^(1<<j)] for j in range(n) if x>>j&1):
        yield from funcs(n,y+(0,))
    yield from funcs(n,y+(1,))



def verify(f,w,i):
    tab=tables(w,i)
    edges=tuple(x for x in range(N) if f[x])
    p=plan(edges,tab)
    scenarios=endpoints(w,i)
    assert all(tables(u,i)==tab for u in scenarios)
    z=sum(w)
    assert len(p.choices) in (1,2) and sum(c.probability for c in p.choices)==1
    for c in p.choices:
        assert c.probability>0
        unresolved=[]
        for x in range(N):
            q=c.tree
            unseen=set(bits)
            while q is not None:
                charge()
                j=1<<q.index
                unseen.remove(j)
                q=q.on if j&x else q.off
            b,=unseen
            if f[x]!=f[x^b]:unresolved.append(x)
        assert c.risks==tuple(Q(sum(u[x] for x in unresolved),z) for u in scenarios)
        charge(N)
        value=Q(sum(w[x] for x in unresolved),z)
        assert min(c.risks)<=value<=max(c.risks)
    for j in (0,1):
        assert sum(c.probability*c.risks[j] for c in p.choices)==p.regret+p.optima[j]
    def certificate(t):
        law=[(1-t)*a+t*b for a,b in zip(*scenarios)]
        @cache
        def best(x,u):
            if u.bit_count()==1:
                return law[x]+law[x|u] if f[x]!=f[x|u] else 0
            charge(u.bit_count())
            return min(best(x,u^b)+best(x|b,u^b) for b in bits if b&u)
        return Q(best(0,N-1),z)
    assert p.optima==tuple(certificate(t) for t in (0,1))
    d=p.dual_weight
    assert 0<=d<=1
    assert certificate(d)==p.regret+(1-d)*p.optima[0]+d*p.optima[1]
    if n<=3:
        def trees(rows,free):
            if len(free)==1:
                j,=free
                yield [x for x in rows if f[x]!=f[x^j]]
                return
            for j in free:
                kids=[trees([x for x in rows if x&j==b],free-{j}) for b in (0,j)]
                for a,b in product(*kids):yield a+b
        costs=[tuple(Q(sum(w[x] for x in r),z) for w in scenarios) for r in trees(range(N),set(bits))]
        regrets=[(a-p.optima[0],b-p.optima[1]) for a,b in costs]
        charge(len(regrets)**2)
        ans=min(map(max,regrets))
        for (a,b),(c,e) in product(regrets,repeat=2):
            if a<b and c>e:
                t=(c-e)/(b-a+c-e)
                ans=min(ans,t*a+(1-t)*c)
        assert ans==p.regret
    return p.regret

for n in (2,3,6,8):
    N=1<<n
    bits=tuple(1<<j for j in range(n))
    if n==6:
        fs=[tuple((x&31).bit_count()>=3 or x==35 for x in range(N))]
    elif n==8:
        fs=[tuple(x.bit_count()>=4 for x in range(N))]
    else:
        fs=funcs(n)
    seen=positive=0
    for f in fs:
        for i in (bits if n<8 else (128,)):
            for w in ([1]*N,[1+(x*x+7*x+4)%17 for x in range(N)]):
                v=verify(f,w,i)
                seen+=1
                positive+=int(v>0)
                if n>=6:print(n,i,w[0],v)
    print("certified",n,seen,positive)
print("units",used)

