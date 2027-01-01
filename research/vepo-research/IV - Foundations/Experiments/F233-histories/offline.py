from itertools import permutations,combinations
from random import Random
from histories import Need,plan,verify
ops=0
def step(n=1):
    global ops
    assert ops+n<=520000
    ops+=n
rand=Random(233)
for n in range(1,6):
    edges=list(combinations(range(n),2))
    peak=0
    for j in range(36):
        req=tuple(tuple(i for i in range(k) if rand.randrange(4)==0) for k in range(n))
        orders=[p for p in permutations(range(n)) if all(p.index(i)<p.index(k) for k in range(n) for i in req[k])]
        needs=[]
        for _ in range(5):
            prefix=rand.choice(orders)[:rand.randrange(n+1)]
            subset=[x for x in range(n) if rand.randrange(3)]
            needs.append(Need(tuple(x for x in subset if x in prefix),tuple(x for x in subset if x not in prefix)))
        needs=tuple(needs)
        # Every set of inspected prefixes of every extension
        one={}
        for order in orders:
            hit=[]
            for t in range(n+1):
                state=order[:t]
                hit.append(sum(1<<i for i,z in enumerate(needs) if set(z.present)<=set(state) and not set(z.absent)&set(state)))
            step(1<<len(hit))
            for mask in range(1<<len(hit)):
                h=0
                for i,v in enumerate(hit):
                    if mask>>i&1:h|=v
                one[h]=min(mask.bit_count(),one.get(h,99))
        best={0:0}
        for r in range(1,4):
            step(len(best)*len(one))
            nxt={}
            for x,a in best.items():
                for y,b in one.items():nxt[x|y]=min(nxt.get(x|y,99),a+b)
            best=nxt
            target=best.get(31)
            h=plan(req,needs,r)
            if target is None:assert h is None
            else:
                assert verify(req,needs,r,h)==target
                peak=max(peak,target)
    print(n,peak,ops)
