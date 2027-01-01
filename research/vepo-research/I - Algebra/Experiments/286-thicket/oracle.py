from functools import cache
from itertools import combinations, product
from thicket import boolean, numeric, shape, size, fork, _solve, _binary
from git_replay import Index
from guards import Leaf
from pilot import trees
def nodes(t,p=(0,)):
    yield p
    for i,kid in enumerate(t[1]):
        yield from nodes(kid,p+(i,))
def below(p,q):
    return q[:len(p)]==p
states=0
def literal(t,limit):
    # A file in a fresh offshoot is denoted by a final -1.
    paths=tuple(nodes(t))
    tips=[p for p in paths if not any(q!=p and below(p,q) for q in paths)]
    exact=[p for p in paths if p not in tips]
    choices=paths+tuple(p+(-1,) for p in paths)
    data=set()
    if limit is None:
        sets=(c for r in range(len(paths)+1) for c in combinations(choices,r))
    else:
        sets=(c for r in range(limit+1) for c in product(choices,repeat=r))
    for c in sets:
        if any(x in paths and below(x,y) for x in c for y in c if x!=y):continue
        if any(c.count(x)>1 for x in paths):continue
        hit=any(x in exact or any(below(p,x) for p in tips) for x in c)
        counts=tuple(sum(below(p,x) for x in c) for p in paths)
        if limit is None:counts=tuple(map(bool,counts))
        data.add((hit,counts+tuple(p in c for p in paths)))
    data=sorted(data)
    bad=sum(1<<i for i,(b,_) in enumerate(data) if b)
    questions=[]
    for a in zip(*(row for _,row in data)):
        questions.append([sum(1<<i for i,v in enumerate(a) if v==j) for j in set(a)])
    @cache
    def ask(domain):
        global states
        assert states<500000
        states+=1
        if not(domain&bad and domain&~bad):return 0
        return 1+min(max(ask(m&domain) for m in parts if m&domain)
                     for parts in questions if all(domain&~m for m in parts))
    result=ask((1<<len(data))-1)
    ask.cache_clear()
    return result
total=0
for n in range(1,9):
    gaps=0
    for t in trees(n):
        f=(t,)
        b=boolean(f)
        d=numeric(f)
        assert d<=b and numeric(f,2*n)==d
        gaps+=b>d
        assert _solve.cache_info().currsize+_binary.cache_info().currsize<=1000000
        if n<=6 or (n==7 and b>d):
            for k in (None,1,2,3):
                total+=1
                expected=b if k is None else numeric(f,k)
                assert literal(t,k)==expected,(t,k,expected)
    print(n,len(trees(n)),gaps,states,total,_solve.cache_info().currsize,_binary.cache_info().currsize,flush=True)
stem=b'a/b/c/d'
arms=[stem+b'/x',stem+b'/y/z']
names=b'a a/b a/b/c a/b/c/d a/o a/b/o a/b/c/o a/b/c/d/o a/b/c/d/x a/b/c/d/x/o a/b/c/d/y a/b/c/d/y/z a/b/c/d/y/o a/b/c/d/y/z/o'.split()
count=0
for r in range(len(names)+1):
    for data in combinations(names,r):
        if any(p.startswith(q+b'/') for p in data for q in data):continue
        idx=Index()
        for p in data:idx.change(p,Leaf(0o100644,b'x'))
        idx.work.clear()
        ok=not any(p==q or p.startswith(q+b'/') or q.startswith(p+b'/') for p in data for q in arms)
        assert fork(idx,stem,b'x',b'y/z')==ok and sum(idx.work.values())<=4
        count+=1
print('fork hosts',count)
