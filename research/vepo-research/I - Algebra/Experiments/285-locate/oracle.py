from functools import cache
from itertools import combinations, product
from git_replay import Index
from guards import Leaf
from locate import locate, capacity

states=0
def run(n):
    global states
    # Empty, opposite-labeled ancestor pairs, and fresh terminal descendant.
    data=[(0,False)]+[(i,b) for i in range(1,n) for b in [True,False]]+[(n,True)]
    bad=sum(1<<i for i,(_,b) in enumerate(data) if b)
    universe=(1<<len(data))-1
    tests=[sum(1<<i for i,(a,_) in enumerate(data) if a>=k) for k in range(1,n+1)]
    tests.extend(1<<i for i,(a,b) in enumerate(data) if b and a<n)
    @cache
    def exact(mask,q,r,e):
        global states
        states+=1
        assert states<=1000000
        if not (mask&bad and mask&~bad):
            return True
        if r==0 or q==0:
            return False
        opts=[t for t in tests if mask&t and mask&~t]
        for c in range(1,(e if mask&1 else q)+1):
            for group in combinations(opts,c):
                blocks=[mask]
                for t in group:
                    blocks=[side for row in blocks for side in (row&t,row&~t) if side]
                if all(exact(z,q-c,r-1,e-c if z&1 else q-c) for z in blocks):
                    return True
        return False
    for q in range(1,5):
        for r in range(1,q+1):
            for e in range(q+1):
                assert exact(universe,q,r,e)==(capacity(q,r,e)>=n),(n,q,r,e)
    exact.cache_clear()
for n in range(1,7):
    run(n)
print('states',states)
x=Leaf(0o100644,b'x')
checks=0
for n in range(1,8):
    keys=[b'/'.join([b'x']*j) for j in range(1,n+1)]
    for j in range(n+2):
        for counts in product(range(3),repeat=min(n,j)):
            idx=Index()
            if j<n:
                idx.change(keys[j],x)
            if j==n:
                idx.change(keys[-1]+b'/far',x)
            for p,k in zip(keys,counts):
                for i in range(k):
                    idx.change(p+b'/'+str(i).encode(),x)
            conflict=any(p==keys[-1] or p.startswith(keys[-1]+b"/") or keys[-1].startswith(p+b"/") for p in idx.files)
            for q,r,e in [(4,4,4),(5,2,5),(6,3,2),(5,5,1),(7,1,7)]:
                assert capacity(q,r,e)>=n
                checks+=1
                assert checks<=2000000
                idx.work.clear()
                ok,t=locate(idx,keys[-1],q,r,e)
                assert ok!=conflict and len(t)<=r,(n,j,counts,ok,t,idx.files)
                assert sum(idx.work.values())==sum(t)<=(q if idx.files else e)
print('hosts x budgets',checks)
