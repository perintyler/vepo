from router import Router
from pathlib import Path
from itertools import product,combinations_with_replacement
import hashlib
src=(Path(__file__).parent.parent/'colors100/test.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='2ed8eaee5241754d4c03cbf57fd26c39923d28fc7349aaeb0a25fe64f13a1e7b'
ns={}
exec(src.decode().split('\nfor k in range(4):')[0],ns)
opt=ns['optimum']
count=steps=0
def exercise(xs,views,loss):
    global count,steps
    count+=1
    steps+=len(xs)
    k=len(views)
    r=Router(xs,views)
    v=list(views)
    healthy=()
    pay=[0]*3
    for i,x in enumerate(xs):
        j=r.start()
        if j is None:assert v.count(x)==k
        else:assert v[j]!=x
        # full greedy replan and independent forced-eviction check
        allpay=opt(xs[i:],tuple(sorted(v)))
        trial=list(v)
        if j is not None:trial[j]=x
        post=opt(xs[i+1:],tuple(sorted(trial)))
        assert allpay==tuple(a+(j is None and c==x) for c,a in enumerate(post))
        assert (j is None)==(ns['plan'](xs[i:],tuple(v))[0][0] is None)
        success=not (loss>>i&1)
        r.finish(success)
        if success:
            healthy+=(x,)
            if j is None:pay[x]+=1
        if j is not None:v[j]=x if success else -1
        assert all(a<=b for a,b in zip(pay,opt(healthy,views)))
    assert r.cost['checks']<=2*len(xs) and r.cost['queries']<=4*len(xs)
for n in range(6):
    for k in range(4):
        for v in combinations_with_replacement(range(-1,3),k):
            for xs in product(range(3),repeat=n):
                for m in range(1<<n):exercise(xs,v,m)
    print(n,count,steps,flush=True)
assert count<600000
for k in (2,3,4,11):
    for t in (0,1,10,1000):
        v=(0,)+(1,)*(k-1)
        for c in (0,1):
            if k==2 and t and c:continue
            xs=(2,)+(0,1)*t+((0,)*k if c==0 else (1,1)+(3,)*(k-2))
            r=Router(xs,v)
            j=r.start()
            assert ns['plan'](xs,v)[1]=={}
            if k>=3 or not t:assert v[j]==c
            assert all(ns['plan'](xs[1:],tuple(2 if p==j0 else x for p,x in enumerate(v)))[1]
                for j0 in range(k) if v[j0]!=c and (k>=3 or not t))
print('lookahead OK')
for n,k,mod,f in [(50000,2,1,1),(50000,3,3,2),(50000,25000,50000,7),(50000,40000,21,11)]:
    v=[-1]*k if mod==1 else [i%mod for i in range(k)]
    r=Router([i%mod for i in range(n)],v)
    b=0
    for i in range(n):
        j=r.start()
        ok=i%f!=0
        if j is not None:
            assert v[j]!=i%mod
            v[j]=i%mod if ok else -1
        else:b+=1
        r.finish(ok)
    assert r.cost['checks']<=2*n and r.cost['queries']<=4*n
    print(k,mod,f,b,r.cost)

