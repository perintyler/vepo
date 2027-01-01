from fractions import Fraction as Q
from random import Random

charged=0
def charge(k):
    global charged
    assert charged+k<=60000
    charged+=k
def rank(rows):
    pivots={}
    for v in rows:
        for i in range(len(v)):
            a=v[i]
            if not a:continue
            if i not in pivots:
                pivots[i]=tuple(Q(x,a) for x in v)
                break
            v=tuple(x-a*y for x,y in zip(v,pivots[i]))
    return len(pivots)
def check(rows,offset):
    n=len(rows)
    full=(1<<n)-1
    charge(2**n*(n+2)+n*(n+1)//2)
    def chosen(s):
        return [x for i,x in enumerate(rows) if s>>i&1]
    b=[x[3:] for x in rows]
    noise=[rank(x[3:] for x in chosen(s)) for s in range(1<<n)]
    v=[rank(chosen(s))-noise[s] for s in range(1<<n)]
    noisy=sum(1<<i for i,x in enumerate(b) if any(x))
    dr=all(v[s]+v[s^(1<<i)^(1<<j)]<=v[s^(1<<i)]+v[s^(1<<j)]
           for s in range(1<<n) for i in range(n) for j in range(i)
           if not s>>i&1 and not s>>j&1)
    assert dr==(v[noisy]==0)
    opt=[max(v[s] for s in range(1<<n) if s.bit_count()<=k) for k in range(n+1)]
    result=[0]*(n+1)
    for I,r in enumerate(noise):
        if I.bit_count()!=r:continue
        closure=sum(1<<i for i in range(n) if noise[I|1<<i]==r)
        for k in range(r,n+1):
            result[k]=max(result[k],min(k-r,v[closure]))
    assert opt==result
    if offset:
        G=[sum(1<<j for j,t in enumerate(b) if t==u) for u in sorted(set(b))]
        result=[0]*(n+1)
        s=0
        for j in range(1,len(G)+1):
            best=max(G,key=lambda g:v[s|g])
            G.remove(best)
            s|=best
            for k in range(j,n+1):
                result[k]=max(result[k],min(k-j,v[s]))
        for p,r in zip(opt,result):
            assert 4*r>=3*p and 36*(p-r)<=5*p+18
    return dr
charge(1)
assert rank([(1,1),(1,0)])==2
rng=Random(76)
for off in (False,True):
    ok=0
    for n in range(3,8):
        for _ in range(6):
            def vec():return tuple(rng.randrange(-1,2) for _ in range(3))
            def unit():
                j=rng.randrange(3)
                return tuple(int(i==j) for i in range(3))
            ok+=check([vec()+(unit() if off else vec()) for i in range(n)],off)
    print("offset",off,"submodular",ok,charged,flush=True)
worst=(Q(1),None)
for p in range(1,181):
    charge(p)
    for g in range(1,p+1):
        v=m=j=0
        while v<p:
            v+=(p-v+g-1)//g
            j+=1
            m=max(m,min(v,p+g-j))
        assert 4*m>=3*p and 36*(p-m)<=5*p+18
        if Q(m,p)<worst[0]:worst=Q(m,p),(p,g)
print("worst",worst,charged)
for g,d in [(2,2),(12,3),(24,3),(36,3)]:
    G=[set(range(d*i,d*i+d)) for i in range(g)]
    for a in range(2,d+1):
        G=[{d*i+a-2 for i in range(t,t+a)} for t in range(0,g,a)]+G
    charge(len(G)**2)
    s=set()
    k=g*(d+1)
    value=0
    for j in range(1,len(G)+1):
        choice=max(G,key=lambda t:len(t-s))
        G.remove(choice)
        s|=choice
        value=max(value,min(k-j,len(s)))
    assert value==(3 if d==2 else 31*g//12)
    print(g,d,value,Q(value,d*g),charged,flush=True)

