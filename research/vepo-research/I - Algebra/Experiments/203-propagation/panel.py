from input import *
import brackets
from chunks import plan
from propagation import Checker,events,optimize
from residuals import search
from random import Random
n=len(d)
trace=tuple(range(n))
count=events(d,trace)
print(TIP,n*(n-1))
for order in (trace,search(d).order):
    price=brackets.Prices(d)
    store,_,_=brackets.optimize(order,8,lambda s:price(s)[0])
    expected,tree,tests=optimize(order,8,count)
    print(expected,tests)
    for t in [plan(order),store.tree,tree]:
        z=Checker(d,t)
        record=[]
        for j in trace:
            valid,cost=z.toggle(j)
            assert valid
            record.append(cost)
        print(sum(record),max(record),z.machine.entries,flush=True)
        if t==tree:assert sum(record)==expected
    rng=Random(203)
    valid=work=0
    for _ in range(2000):
        j=rng.randrange(n)
        m=z.selected
        old=tuple(z.values)
        target=m^(1<<j)
        ok,cost=z.toggle(j)
        assert ok==all(not x&~target for i,x in enumerate(d) if target>>i&1)
        if not ok:assert z.selected==m and tuple(z.values)==old
        else:assert z.selected==target
        valid+=ok;work+=cost
    print(valid,work)
from ports import Ports
p=Ports(d)
print('cover comparisons on monotone input',sum(x.bit_count() for x in p.parents))
