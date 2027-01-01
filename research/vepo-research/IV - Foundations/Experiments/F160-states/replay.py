from itertools import product,permutations,combinations
from functools import cache
m=4
perms=list(permutations(range(m)))
empty=(-1,)*m
ops=0
def tick(v=1):
    global ops
    ops+=v
    assert ops<280000
def norm(state):
    # Each unfinished layer stores a matching of known input to output.
    # Collapse completed stages, identifying labels across each such layer.
    out=[]
    label=list(range(m))
    for layer in state:
        if -1 not in layer:
            label=[layer[s] for s in label]
        else:
            seen=tuple(layer[s] for s in label)
            if not out and seen[0]!=-1:
                label=[seen[0]]+[i for i in range(m) if i!=seen[0]]
                continue
            out.append(seen)
            label=list(range(m))
    if not out:return ()
    # Relabel boundaries. Order known outputs by incoming order, unknown by
    # first downstream switch they hit.
    order=list(range(m))
    rep=[]
    for i,row in enumerate(out):
        def reach(u):
            for j in range(i+1,len(out)):
                u=out[j][u]
                if u==-1:return j
            return len(out)
        fixed=[row[s] for s in order if row[s]!=-1]
        order2=fixed+sorted([v for v in range(m) if v not in row],key=reach)
        rep.append(tuple(order2.index(row[s]) if row[s]!=-1 else -1 for s in order))
        order=order2
    return tuple(rep)
def choices(row):
    d=[i for i in range(m) if row[i]==-1]
    for r in range(len(d)):
        for subset in combinations(d,r):
            possible=set()
            for p in perms:
                if all(b==-1 or p[i]==b for i,b in enumerate(row)):
                    a=p if r==len(d)-1 else tuple(p[i] if i in subset else v for i,v in enumerate(row))
                    possible.add(a)
            yield r,sorted(possible)
@cache
def can(state,R,b):
    tick()
    if not state:return True
    if not R or b<state.count(empty):return False
    if R==1:
        A={0}
        need=0
        for row in state:
            hit={row[i] for i in A if row[i]!=-1}
            s=len(A)-len(hit)
            need+=min(s,row.count(-1)-1)
            A=hit|({v for v in range(m) if v not in row} if s else set())
        return need<=b
    lists=[list(choices(row)) for row in state]
    if R==3:
        lists[0]=lists[0][:2]
        for i in range(1,len(state)):
            lists[i]=[next(a for a in lists[i] if a[0]==j) for j in range(m)]
    for batch in product(*lists):
        tick()
        spend=sum(c for c,p in batch)
        if spend==0 or spend>b:continue
        # At most one free advance per known start in sequential fallback.
        def replies():
            for a in product(*(p for c,p in batch)):
                tick()
                yield norm(a)
        if all(can(s,R-1,b-spend) for s in replies()):return True
    return False
for n in (4,):
    q=n*(m-1)-3*(m-2)
    print(n,q,can((empty,)*n,3,q-1),can.cache_info(),ops,flush=True)
