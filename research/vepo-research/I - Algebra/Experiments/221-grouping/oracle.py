from grouping import optimize,possible,peel
from itertools import permutations,product,combinations,combinations_with_replacement
from channels import Channels
from onlinevotes import compile_stream
from progress import _bits
from random import Random
rng=Random(221)
cases=probes=orders=savings=fails=0
def run(d,teams):
    global cases,probes,orders,savings,fails
    n=len(d)
    base=Channels(d,teams,range(n))
    prices=[]
    for t in permutations(range(n)):
        x=0
        orders+=1
        for i in t:
            x|=1<<i
            if d[i]&~x:break
        else:
            z=compile_stream(d,base)
            prices.append(sum(len(z.step(i)) for i in t))
    result=optimize(d,teams,range(n))
    cases+=1
    probes+=result.probes
    assert result.exact and result.lower<=result.price==min(prices)
    savings+=prices[0]>result.price
    fails+=result.lower<result.price
for n in range(1,6):
    arcs=list(combinations(range(n),2))
    for mask in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if mask>>t&1:d[j]|=d[i]
        assignments=product(range(n),repeat=n) if n<5 else [tuple(rng.randrange(2) for _ in range(n))]
        for teams in assignments:
            if n==5 or tuple(dict.fromkeys(teams))==tuple(range(max(teams)+1)):run(d,teams)
print(cases,orders,probes,savings,fails)
rows=[(c,d) for d in range(1,8) for c in range(1,d+1) if not c&~d]
conflicts=tests=0
for group in combinations_with_replacement(rows,3):
    works=False
    for seq in permutations(range(3)):
        before=0
        for v in seq:
            after=before|1<<v
            if all(not c&~after and d&~before for c,d in group):works=True
            before=after
    assert works==possible([1,2,4],group)==(peel([1,2,4],[group]) is not None)
    conflicts+=not works and all(possible([1,2,4],pair) for pair in combinations(group,2))
    tests+=1
print(tests,conflicts)
