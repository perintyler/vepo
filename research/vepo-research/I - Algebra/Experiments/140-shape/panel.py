import json
from pathlib import Path
from itertools import product
from collections import Counter
from git_replay import Index,TIP,fold,snapshot
from guards import prefixes,Plan,compose
from verify_prices import history
from optima import recover
from shape import minimum,Probes
jobs,edges,p=history()
n=len(jobs)
ref=fold([e for job in jobs for e in job],Counter())
final=snapshot(TIP)
def execute(x):
    index=Index()
    plan=Plan()
    tally=Counter()
    total=Counter()
    for phase in sorted(set(x)):
        b=fold([e for i,j in enumerate(jobs) if x[i]==phase for e in j],Counter())
        inputs=dict(b.inputs)
        empty=set(b.roots)-inputs.keys()
        paths={a for e in empty for a in prefixes(e)}
        supported={a for p in inputs for a in prefixes(p)}
        shared=Probes(tuple(empty),tuple(paths-supported))
        z=minimum(inputs,empty,index.files)
        def count(p):
            tally['count']+=1
            return index.counts[p] if p else len(index.files)
        def leaf(p):
            tally['leaf']+=1
            return index.files.get(p)
        before=tally.total()
        assert z.proves(inputs,empty,leaf,count)
        assert tally.total()-before==z.size(inputs)<=shared.size(inputs)
        assert shared.proves(inputs,empty,index.files.get,lambda p:index.counts[p])
        total['shared']+=shared.size(inputs)-len(inputs)
        total['trie']+=1+len({a for p in index.files.keys()|empty for a in (*prefixes(p),p)})
        total['point']+=len(z.absent)
        assert index.execute(b)
        plan=compose(plan,b)
    assert index.files==final and plan==ref
    v=index.work['value']
    assert tally['leaf']==v+total['point']
    return (v,index.work['shape'],total['shared'],tally['count'],total['point'],total['trie'])
print(TIP)
for h in (1,2,3,4,8,n):
    print('reference',h,execute([i*h//n for i in range(n)]),flush=True)
for h,name in [(3,'all3.json'),(4,'cert4.json')]:
    rows=[[abs(i*h//n-t) for t in range(h)] for i in range(n)]
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    r=recover(rows,edges,x,q,f)
    assert r.exact
    histogram=Counter()
    for y in product(*r.domains):
        if r.accepts(y):
            v,a,b,c,d,t=execute(y)
            assert v+sum(row[k] for row,k in zip(rows,y))==r.price
            histogram[a,b,c,d,t]+=1
    print('optima',h,sum(histogram.values()),len(histogram),sorted(histogram.items())[:12])
    print('shape',sorted(Counter({z:sum(k for (a,b,c,d,t),k in histogram.items() if c+d==z)
                                 for a,b,c,d,t in histogram for z in [c+d]}).items()))
