from network import *
from itertools import product
cost=Counter()
def oracle(f,n):
    cost['masks']+=1<<n
    assert cost['masks']<100000
    models=[m for m in range(1<<n) if sat(f,m)]
    good=set(models)
    bad=set()
    for x,y in combinations(models,2):
        cost['pairs']+=1
        assert cost['pairs']<5000000
        if x&y not in good or x|y not in good:
            bad.add(x^y)
    guard,work=hitting([tuple(members(z)) for z in sorted(bad)])
    cost['search']+=work
    imp,_=consequences(f,n)
    for i in range(1,n+1):
        forced=(1<<n)-1
        for m in models:
            if m&bit(i): forced&=m
        assert forced==imp[i]
    raw,_=from_edges(f,n)
    assert (certificates(f) is not None)==(not residual(f,raw))
    rep,q=quotient(f,imp)
    r=residual(q,imp)
    cover,vis=hitting(sorted(set(map(pair,r))))
    cost['search']+=vis
    assert cost['search']<1000000
    assert bool(bad)==bool(r) and len(guard)<=len(cover)
    if not r: assert count(imp)[0]==len(models)
    compact=[c for c in q if len(c)==2]+list(r)
    # A semantic binary simplification must retain its actual implications.
    compact.extend((-i,j) for i in set(rep.values()) for j in members(imp[i]) if rep[j]==j and i!=j)
    compact.extend(e for i,j in rep.items() if i!=j for e in ((-i,j),(-j,i)))
    g=[(v*5+len(f))%7-3 for v in range(n)]
    target=max((sum(g[i-1] for i in members(m)),-m) for m in models)
    assert guarded(compact,g,cover,cost)==target
    return len(models),len(guard),len(cover)

if __name__=='__main__':
    ternary=[tuple(sorted(s*x for s,x in zip(signs,(1,2,3))))
        for signs in product((-1,1),repeat=3) if abs(sum(signs))!=3]
    allc=[(-x,y) for x in range(1,4) for y in range(1,4) if x!=y]+ternary
    lengths=Counter()
    for m in range(1<<len(allc)):
        f=tuple(sorted(c for i,c in enumerate(allc) if m>>i&1))
        _,h,k=oracle(f,3)
        lengths[h,k]+=1
    print('all 3-bit CNFs',sorted(lengths.items()))
    for n in range(1,5):
        formulas=[]
        for i in range(n):
            a,b,c=2+3*i,3+3*i,4+3*i
            formulas.extend([(-c,-a,b),(-a,1,c),(-b,a),(-1,a)])
        f=tuple(sorted(formulas))
        result=oracle(f,1+3*n)
        print('challenger',n,result)
        assert result==(2*3**n,1,n)
        if n<=3:
            moved=tuple(sorted(c for j in range(n) for c in ((-3*j-1,3*j+2,3*j+3),(-3*j-3,3*j+1))))
            print('moved',n,oracle(moved,3*n))
    print('work',dict(cost))
