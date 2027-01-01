from stuck import solve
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
    result=solve(d,teams,range(n))
    cases+=1
    probes+=result.work
    assert result.graph_bound<=result.price==min(prices)
    savings+=prices[0]>result.price
    fails+=result.graph_bound<result.price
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
for mask in range(1,128):
    series=list(_bits(mask))
    n=3+len(series)
    run([1,2,4]+[(e+1)|(1<<(i+3)) for i,e in enumerate(series)],[0,0,0]+[1]*len(series)) if n<=6 else None
print(cases,orders,probes,savings,fails)
