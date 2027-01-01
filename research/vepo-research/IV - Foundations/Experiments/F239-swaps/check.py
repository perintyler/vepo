from itertools import permutations,combinations
from functools import cache
from random import Random
ops=0
def step():
    global ops
    assert ops<495000
    ops+=1
def components(vertices,neighbors):
    left=set(vertices)
    out=[]
    while left:
        root=left.pop()
        queue=[root]
        for x in queue:
            for y in neighbors[x]:
                if y in left:
                    left.remove(y)
                    queue.append(y)
        out.append(frozenset(queue))
    return out
@cache
def base(n):
    perms=list(permutations(range(n+1)))
    neighbors={p:[p[:i]+(p[i+1],p[i])+p[i+2:] for i in range(n)] for p in perms}
    cuts={p:sum(1<<x for x in p[:p.index(n)]) for p in perms}
    cubes={s:[s^(1<<j) for j in range(n)] for s in range(1<<n)}
    rules=[]
    for x,y in combinations(range(n),2):
        for triple in ((n,x,y),(x,y,n),(y,x,n)):
            for early in (True,False):rules.append((triple,early))
    bad={p:sum(1<<i for i,((x,y,z),early) in enumerate(rules)
          if (p.index(x)<p.index(y))==early and (p.index(x)<p.index(z))==early) for p in perms}
    return perms,neighbors,cuts,cubes,rules,bad
def compute(n,mask,pairs=()):
    step()
    perms,neighbors,cuts,cubes,rules,bad=base(n)
    safe=[p for p in perms if not bad[p]&mask and all(p.index(x)<p.index(y) for x,y in pairs)]
    if not safe:return 0
    comp=components(safe,neighbors)
    actual=[frozenset(cuts[x] for x in c) for c in comp]
    pre=set()
    post=set()
    units=[]
    ban=[]
    for x,y in pairs:
        if x==n:units.append((y,False))
        elif y==n:units.append((x,True))
        else:
            pre.add((x,y))
            post.add((x,y))
    for i,((x,y,z),early) in enumerate(rules):
        if not mask>>i&1:continue
        if x==n:ban.append((y,z,not early))
        elif early:pre.add((y,x))
        else:post.add((x,y))
    for graph,in_pre in ((pre,True),(post,False)):
        for t in range(n):
            graph.update({(x,y) for x,k in graph for l,y in graph if k==t==l})
        units.extend((x,not in_pre) for x,y in graph if x==y)
    def feasible(s):
        return (all((s>>i&1)==v for i,v in units)
               and all(not (s>>x&1)==(s>>y&1)==v for x,y,v in ban)
               and all((s>>y&1)<=(s>>x&1) for x,y in pre|post))
    good=[s for s in cubes if feasible(s)]
    pred=components(good,cubes)
    assert set(actual)==set(pred) and len(actual)==len(pred)<=2**(n//2)
    return len(pred)
for n in (2,3):
    count=0
    peak=0
    for mask in range(1<<len(base(n)[4])):
        k=compute(n,mask)
        count+=k>0
        peak=max(peak,k)
    print(n+1,count,peak,ops)
rand=Random(239)
for n in (4,5):
    peak=0
    for _ in range(1500):
        mask=sum(1<<i for i in range(len(base(n)[4])) if rand.randrange(8)==0)
        pairs=[(i,j) for i,j in permutations(range(n+1),2) if rand.randrange(24)==0]
        peak=max(peak,compute(n,mask,pairs))
    print(n+1,peak,ops)
state=set(combinations('abcd',2))
for flip in ('','bd','ac','cd','ab','bc','ad'):
    if flip:state.remove(tuple(flip))
    assert all(tuple(x) not in state or tuple(y) in state for x,y in [('bd','ab'),('cd','bc'),('ac','cd')])
safe=[''.join(p) for p in permutations('abcd') if all(p.index(x[0])>p.index(x[1]) or p.index(y[0])<p.index(y[1]) for x,y in [('bd','ab'),('cd','bc'),('ac','cd')])]
assert 'abcd' in safe and 'dcba' in safe and not set(safe)&{'bacd','acbd','abdc'}
print('review',safe)
