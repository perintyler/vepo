from lean475 import *
from itertools import combinations
import ast
root=Path(__file__).parent
p=ast.literal_eval([line.split(" ",2)[2].rsplit(" ",1)[0] for line in (root/"checked.log").read_text().splitlines() if line.startswith("winner ")][-1])
W,L=Work(),Work()
names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
events={}
gain=0
for n,s in p.items():
    t=ts[n]
    M=make(t,C,W)
    a=sum(M.prices[i] for i in select(M,L))
    b=sum(M.prices[i] for i in range(n) if s>>i&1)
    bad=set()
    for x in subsets(M.optional):
        words=assemble(data0,fixed,x)
        d=t.encode(u.encode() for u in words if len(u)==n)
        values=t.direct(d)
        extra=min(v for i,v in enumerate(values) if s>>i&1)-min(values)
        assert extra in (0,1)
        if extra:bad.add(x)
    assert bad and a>b
    events[n]=(M.optional,bad)
    gain+=a-b
    print(n,s,a,b,len(bad))
for (m,u),(n,v) in combinations(events.values(),2):
    assert not any(not ((x^y)&m&n) for x in u for y in v)
assert gain==609
print(gain,dict(W),dict(L))
