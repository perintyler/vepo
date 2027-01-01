from itertools import product,combinations
from collections import Counter
from random import Random
from reduction import alias,separate,linearize,tests
from three import compile_menu
C=Counter()
rng=Random(113)
def linear(t):
    return all(sum(a==b for a,b in zip(u,v))<2 for u,v in combinations(t,2))
def pm(t,n):
    by=[[e for e in t if e[0]==i] for i in range(n)]
    def rec(i,s,r):
        if i==n:return True
        return any(rec(i+1,s|{b},r|{c}) for a,b,c in by[i] if b not in s and c not in r)
    return rec(0,set(),set())
def physical(t):
    blocks=[]
    for axis in range(3):
        for v in range(2):
            x={i*2 for i,e in enumerate(t) if e[axis]==v}
            y={i+1 for i in x}
            blocks.extend([x,y,x|y])
    must=set()
    optional=set()
    for g in blocks:
        (must if len(g)==2 else optional).update(combinations(sorted(g),2))
    optional=sorted(optional-must)
    def connected(g,edges):
        seen={min(g)}
        while True:
            old=len(seen)
            for a,b in edges:
                if a in g and b in g and (a in seen or b in seen):seen.update([a,b])
            if len(seen)==old:return len(seen)==len(g)
    for k in range(len(optional)+1):
        for choice in combinations(optional,k):
            C.update(subsets=1)
            if all(connected(g,must|set(choice)) for g in blocks):return k+len(must)
def component(n,edges):
    labels=list(range(n))
    for i,j in edges:
        if labels[i]!=labels[j]:
            labels=[labels[i] if a==labels[j] else a for a in labels]
    def canon(labels):
        ids={}
        return [ids.setdefault(i,len(ids)) for i in labels]
    return canon(labels)
def check(t):
    expected=physical(t)
    n=len(t)*2
    matched=pm(t,2)
    assert matched==(expected==6*(len(t)-2)+2)
    C.update(system=1,matched=matched)
    greedy_max=0
    for wire in (False,True):
        args,slots=(separate if wire else alias)(t)
        p,q,rows,costs,variable=args
        opt=compile_menu(*args,storage=None if wire else slots)
        greedy=compile_menu(*args,storage=None if wire else slots,greedy=True)
        width=len(slots) if wire else n
        assert len(opt.probes)==expected+width-n
        assert len(greedy.probes)>=len(opt.probes)
        C.update(opt=expected,extra=width-n,greedy_gap=len(greedy.probes)-len(opt.probes))
        if wire:
            for order in opt.orders:
                groups=component(width,[(a,b) for a,b,k in order.edges if k<3])
                assert groups==[list(dict.fromkeys(slots)).index(i) for i in slots]
                C.update(contracts=1)
        pairs=[]
        for mask in rows:
            ids=iter(range(len(slots)) if wire else slots)
            def emit(plan):
                out=[]
                for name,_,size in plan:
                    word=[next(ids) for i in range(size)]
                    if name in mask:out.extend(word)
                return out
            x,y=emit(p),emit(q)
            assert len(x)==len(y)
            pairs.append(list(zip(x,y)))
        scores=[]
        for x,y in product(range(-3,4),repeat=2):
            prices={'x':x,'y':y}
            order=sorted(range(len(rows)),key=lambda i:(sum(prices.get(a,costs[a]) for a in rows[i]),
                 sum(1<<j for j,a in enumerate(costs) if a in rows[i])))
            scores.append((prices,order))
        def words():
            for w in product(range(2),repeat=n):
                yield tuple(w[i] for i in slots) if wire else w
            if wire:
                for _ in range(8):yield tuple(rng.randrange(3) for i in slots)
                for i in range(min(width,6)):yield tuple(int(x==i) for x in range(width))
        for w in words():
            bad={i for i,e in enumerate(pairs) if any(w[a]!=w[b] for a,b in e)}
            answers=opt.evaluate(lambda a,b:w[a]==w[b])
            assert answers==greedy.evaluate(lambda a,b:w[a]==w[b])
            for prices,order in scores:
                truth=next((rows[i] for i in order if i in bad),None)
                exp=None if truth is None else (sum(prices.get(a,costs[a]) for a in truth),truth)
                assert opt.lookup(answers,prices)==exp
                C.update(priced=1)
A=list(product(range(2),repeat=3))
for i in range(256):
    t=[e for j,e in enumerate(A) if (i>>j)&1]
    z=linearize(t,2)
    assert linear(z) and pm(z,2+2*len(t))==pm(t,2)
    C.update(linearized=1)
    if linear(t) and t and all(len(set(a))==2 for a in zip(*t)):check(t)
print(C)
