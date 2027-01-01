from pilot import trees
from thicket import numeric,_solve,size
from cushion import compile_forest,verify
from git_replay import Index
from guards import Leaf,prefixes
from itertools import product
x=Leaf(0o100755,b'x')
def tips(t,p=b'r'):
    if not t[1]:yield p
    for i,ch in enumerate(t[1]):
        yield from tips(ch,p+b'/'+str(i).encode())
def comparable(p,q):
    return p==q or p.startswith(q+b'/') or q.startswith(p+b'/')
def run(host,f,paths):
    idx=Index()
    for k in host:idx.change(k,x)
    idx.work.clear()
    good=not any(comparable(p,q) for p in paths for q in host)
    assert verify(idx,f)==good
    cost=sum(idx.work.values())
    assert cost<=f[0].worst
    return cost
count=tests=rejects=0
for n in range(1,9):
    for t in trees(n):
        paths=list(tips(t))
        opt=numeric((t,))
        assert _solve.cache_info().currsize<400000
        try:f=compile_forest(paths)
        except ValueError:
            rejects+=1
            continue
        a=f[0]
        count+=1
        assert opt==a.worst,(t,opt,a)
        if a.tight:assert numeric(((1,(t,)),))==opt+1
        above=sorted({k for p in paths for k in prefixes(p)})
        dense=[p+s for p in above for s in (b'/u',b'/v')]
        assert run([],f,paths)==a.empty
        assert run(dense,f,paths)==a.worst
        for k in product(range(3),repeat=len(above)):
            h=[p+s for p,c in zip(above,k) for s in (b'/u',b'/v')[:c]]
            for conflict in [None,*paths,*above]:
                tests+=1
                assert tests<2000000
                data=h if not conflict else [p for p in h if not comparable(p,conflict)]+[conflict]
                run(data,f,paths)
    print(n,count,rejects,tests,_solve.cache_info().currsize,flush=True)
