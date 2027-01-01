from dp import *
import random,itertools
r=random.Random(5701)
work=Counter()
for i in range(161):
    n=r.randint(1,4)
    dom={p:(1<<r.randint(1,3))-1 for p in range(n)}
    costs={p:[r.randint(-2,3) for b in bits(m)] for p,m in dom.items()}
    paid={p:r.randint(0,m) for p,m in dom.items()}
    boxes=tuple(tuple((p,r.randint(1,dom[p])) for p in sorted(r.sample(range(n),r.randint(1,n)))) for _ in range(r.randint(0,6)))
    if i==0:
        dom={0:3,1:3}
        paid={0:2,1:2}
        boxes=(((0,1),(1,1)),)
        costs={0:[0,0],1:[0,0]}
    Q=r.randint(1,10) if i else 2
    F=optimize(dom,boxes,costs,paid,work,20,Q)
    verify(F,paid,costs,boxes)
    oracle=set()
    for ms in itertools.product(*(range(1,v+1) for v in dom.values())):
        work['masks']+=1
        assert work['masks']<=200000
        def legal():
            for combo in itertools.product(*map(bits,ms)):
                work['probes']+=1
                assert work['probes']<=10**6
                if any(all(combo[p]&bad for p,bad in box) for box in boxes): return False
            return True
        if legal():
            q=sum((v&paid[p]).bit_count() for p,v in enumerate(ms))
            if q>Q: continue
            c=sum(max(costs[p][b.bit_length()-1] for b in bits(m)) for p,m in enumerate(ms))
            v=1
            for m in ms: v*=m.bit_count()
            oracle.add((c,q,v))
    best={(c,q,v) for c,q,v in oracle if not any(a<=c and b<=q and n>=v and (a,b,n)!=(c,q,v) for a,b,n in oracle)}
    assert {(c,q,v) for c,q,v,d in F}==best,(i,F,best)
    if i==0:
        print('pair ban',F)
        assert min(q for c,q,v,d in F if v>=2)==2
print('161 cases',work)
