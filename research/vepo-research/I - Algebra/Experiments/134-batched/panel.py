from probes import discover
import json
from pathlib import Path
from itertools import product
from verify_prices import history
from optima import recover
from teams import factor

jobs,edges,_=history()
n=len(jobs)
for h,name in [(3,'all3.json'),(4,'cert4.json')]:
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    costs=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    z=recover(costs,edges,x,q,f)
    assert z.exact
    active={i for i,d in enumerate(z.domains) if len(d)>1}
    coupled=sorted({i for edge in z.pairs for i in edge})
    choices=[d for d in product(*(z.domains[i] for i in coupled))
             if all((d[coupled.index(i)],d[coupled.index(j)]) in pairs for (i,j),pairs in z.pairs.items())]
    def choose(scores):
        vec=[max(d,key=scores[i].__getitem__) for i,d in enumerate(z.domains)]
        row=max(choices,key=lambda t:sum(scores[i][v] for i,v in zip(coupled,t)))
        for i,v in zip(coupled,row):vec[i]=v
        assert z.accepts(vec)
        return vec
    terms=[(i,j,[[w*(a<b) if a<=b else z.price+1 for b in range(h)] for a in range(h)]) for i,j,w in edges]
    t=factor([h]*n,terms,choose)
    inferred=discover([h]*n,choose,batched=True)
    assert t.blocks==inferred.blocks
    print("queries",h,inferred.rank,inferred.calls,inferred.basis_calls,inferred.insertion_calls,inferred.prefix_calls,inferred.pair_calls)
    winners=[row for row in product(*z.domains) if z.accepts(row)]
    groups=[b for b in t.blocks if set(b)&active]
    from math import prod
    from collections import Counter
    def partitions(items):
        if not items:
            yield ()
            return
        i=items[0]
        for part in partitions(items[1:]):
            yield ((i,),)+part
            for j,b in enumerate(part):
                yield part[:j]+((i,)+b,)+part[j+1:]
    C=Counter()
    for part in partitions(sorted(active)):
        ok=prod(len({tuple(w[i] for i in b) for w in winners}) for b in part)==len(winners)
        assert ok==all(any(set(a)<=set(b) for b in part) for a in groups)
        C.update(tested=1,autonomous=ok)
    print(h,t.rank,t.calls,t.bits,len(t.affine),len(t.blocks),len(winners),groups,
          [len({tuple(w[i] for i in b) for w in winners}) for b in groups],C)
