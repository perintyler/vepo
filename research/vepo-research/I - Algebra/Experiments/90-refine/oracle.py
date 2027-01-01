from collections import Counter,defaultdict
from itertools import product,count
from random import Random
from refine import normal,join,refine,Transport
rng=Random(907)
C=Counter()
def slots(p,k):
    pos=count()
    layout=[(g[0],[tuple(next(pos) for _ in range(d)) for d in (g if len(g)==1 else g[1:])]) for g in p]
    def at(s):return tuple(x for i,v in layout for x in v[int(len(v)==2 and i in s)])
    masks=[frozenset(i for i in range(k) if j>>i&1) for j in range(2**k)]
    return {s:at(s) for s in masks},next(pos)

def blocks(t):
    d=defaultdict(set)
    for s,row in t.items():
        for i,x in enumerate(row):
            d[x].add((s,i))
    return set(map(frozenset,d.values()))
def check(p,q,k):
    a,n=slots(p,k)
    b,m=slots(q,k)
    T=refine(p,q)
    U=refine(q,p)
    A,B=blocks(a),blocks(b)
    same=all(len(a[s])==len(b[s]) for s in a)
    assert (normal(p)==normal(q))==(same and A==B)
    ok=same and all(any(y<=x for x in A) for y in B)
    assert ok==isinstance(T,Transport),(p,q,ok,T)
    C.update(cases=1,yes=ok,material=ok and normal(p)!=normal(q),same=same)
    if ok:
        data=T.apply(tuple(range(n)))
        assert len(data)==m and all(a[s]==tuple(data[j] for j in b[s]) for s in a)
    elif T.slot is None:
        assert len(a[T.settings[0]])!=len(b[T.settings[0]])
    else:
        v,w=T.settings
        assert len(v^w)==1
        i=a[v].index(T.slot)
        j=b[w].index(b[v][i])
        assert a[w][j]!=T.slot
        C['binary']+=1
    J=join(p,q)
    assert J==join(q,p)
    if not same:
        assert J is None
        return
    parts={x&y for x in A for y in B if x&y}
    legal={frozenset(a)} | {frozenset(s for s in a if (i in s)==v) for i in range(k) for v in (0,1)}
    feasible=all(frozenset(s for s,j in h) in legal for h in parts)
    assert (J is not None)==feasible,(p,q,parts,J)
    if J is not None:
        C['join']+=1
        C['proper']+=not ok and not isinstance(U,Transport)
        assert blocks(slots(J,k)[0])==parts
        assert join(J,p)==J
        assert refine(p,J)==refine(p,normal(p)).then(refine(normal(p),J))
        if ok:
            assert refine(p,J)==T.then(refine(q,J))
            C['composed']+=1

S=[(1,)]+[(i,a,b) for i in range(2) for a,b in [(1,0),(0,1),(1,1)]]
plans=[row for j in range(3) for row in product(S,repeat=j)]
for p,q in product(plans,repeat=2):check(p,q,2)
atomic=[(1,)]+[(i,a,1-a) for i in range(2) for a in range(2)]
for p,q in product(list(product(atomic,repeat=3)),repeat=2):check(p,q,2)
print(C)
for _ in range(3000):
    k=rng.randint(1,5)
    p=[(rng.randint(0,5),) if rng.randrange(2) else (rng.randrange(k),rng.randint(0,4),rng.randint(0,4)) for _ in range(rng.randint(1,9))]
    def mutate():
        q=[]
        for g in p:
            if len(g)==1 and rng.randrange(2):
                m=rng.randint(0,g[0])
                q.extend([(g[0]-m,),(rng.randrange(k),m,m)])
            else:q.append(g)
        if rng.randrange(2):rng.shuffle(q)
        return q
    check(p,mutate(),k)
    check(mutate(),mutate(),k)
print(C)
