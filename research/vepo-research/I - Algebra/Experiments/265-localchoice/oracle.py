from localchoice import split,assemble
from itertools import product
from math import prod
cases=accepted=paths=0
def routes(edges,start,end):
    d={start:[(start,)]}
    for a,b in sorted(edges):
        d.setdefault(b,[]).extend(p+(b,) for p in d.get(a,[]))
    return d.get(end,[])
for n in range(5):
    edges=[(i,j) for j in range(n) for i in range(-1,j)]
    for s in range(1<<len(edges)):
        e=[a for i,a in enumerate(edges) if s>>i&1]
        family=routes(e,-1,n-1)
        cases+=1
        paths+=len(family)
        assert paths<=100000
        if not family:
            try:split(e,n-1)
            except ValueError:continue
            raise AssertionError
        win=split(e,n-1)
        cuts=sorted(set.intersection(*map(set,family)))
        assert list(win)==list(zip(cuts,cuts[1:]))
        assert len(family)==prod(x.count for x in win.values())
        sets=[routes(x.edges,x.start,x.stop) for x in win.values()]
        assert {(-1,)+assemble(win,dict(zip(win,p))) for p in product(*sets)}==set(family)
        accepted+=1
print(cases,accepted,paths)
