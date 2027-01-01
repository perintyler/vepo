from functools import cache
from itertools import product,combinations_with_replacement
from random import Random
from subsidy import designated,waves
rng=Random(288)
states=0
def table(tasks):
    global states
    vals=list(product(*[range(len(t)) for t in tasks]))
    n=len(vals)
    allrows=(1<<n)-1
    ok=sum(1<<i for i,r in enumerate(vals) if all(t[x][0] for t,x in zip(tasks,r)))
    queries=[]
    for k,t in enumerate(tasks):
        for j in range(1,len(t[0])):
            queries.append(sum(1<<i for i,r in enumerate(vals) if t[r[k]][j]))
    def cuts(domain):
        for q in queries:
            a=domain&q
            if 0<a<domain:
                yield domain-a,a
    @cache
    def depth(d):
        global states
        assert states<1000000
        states+=1
        if not (d&ok and d&~ok):return 0
        return 1+min(max(depth(a),depth(b)) for a,b in cuts(d))
    @cache
    def empty(d,w):
        if not d&~ok:return 0
        return 1+min(empty(a,w-1) for a,b in cuts(d) if max(depth(a),depth(b))<w)
    w=depth(allrows)
    result=w,empty(allrows,w),empty(allrows,w+1)
    depth.cache_clear()
    empty.cache_clear()
    return result
def target(mask):
    return tuple((mask>>x&1,int(x>0),*(x>>j&1 for j in range(3))) for x in range(8))
def multiplexer():
    return ((1,0,0,0,0,0),)+tuple((a^b if q else 1-x,1,q,x,a,b)
                       for q,x,a,b in product(range(2),repeat=4))
tasks=[target(mask) for mask in range(1,255,2)]+[multiplexer()]
local=[table((t,))[:2] for t in tasks]
print('local',sorted(set(local)),local[-1],flush=True)
for i in range(180):
    a=i%len(tasks)
    b=rng.randrange(len(tasks))
    rows=[local[a],local[b]]
    assert table((tasks[a],tasks[b]))==(sum(w for w,_ in rows),designated(rows),designated(rows,1))
print('products',180,states,flush=True)
steps=0
@cache
def search(row,h):
    global steps
    assert steps<100000
    steps+=1
    if not row:return 0
    best=1000
    for mask in range(1,1<<len(row)):
        a=[x for i,x in enumerate(row) if mask>>i&1]
        rest=tuple(x for i,x in enumerate(row) if not mask>>i&1)
        if sum(e>1 for w,e in a)<=h:
            best=min(best,1+search(rest,h+sum(w-1 for w,e in a)))
    return best
n=0
for k in range(7):
    for row in combinations_with_replacement([(1,1),(2,1),(2,2),(3,2),(6,3),(8,1)],k):
        for h in range(4):
            result=waves(row,h)
            assert search(row,h)==(1000 if result is None else len(result))
            n+=1
print('schedules',n,steps)
