from depth import compile_forest,partition,price,search
from git_replay import Index,fold,TIP,snapshot
from verify_prices import history
from test_depth import A,B,check
from collections import Counter
from pathlib import Path
import json
jobs,edges,p=history()
n=len(jobs)
final=snapshot(TIP)
def execute(x):
    idx=Index()
    stats=Counter()
    for phase in sorted(set(x)):
        b=fold([e for i,j in enumerate(jobs) if x[i]==phase for e in j],Counter())
        ins=dict(b.inputs)
        empty=set(b.roots)-ins.keys()
        f=compile_forest(ins,empty)
        def leaf(p):
            stats['point']+=1
            return idx.files.get(p)
        def count(p):
            stats['count']+=1
            return idx.counts[p]
        paths=partition(f)
        stats["chain_bound"]+=len(ins)+sum(price(len(path)) for path in paths)
        calls=[]
        def read(v):calls.append(1);return v
        assert all(search(path,True,lambda p:read(idx.files.get(p)),lambda p:read(idx.counts[p])) for path in paths)
        stats["chain"]+=len(ins)+len(calls)
        before=stats['count']+stats['point']
        assert f.accepts(leaf,count)
        probes=stats['count']+stats['point']-before
        assert probes<=f.upper
        stats.update(dict(lower=f.lower,upper=f.upper,shared=f.shared,actual=probes,
                          best_bound=min(f.shared,f.upper),reads=len(ins)))
        for q in sorted(empty)[:1]:
            assert not check(f,idx.files|{q+b'/z':A})[0]
            stats['bad']+=1
        for q in sorted(ins)[:1]:
            assert not check(f,idx.files|{q:B})[0]
            stats['bad']+=1
        assert idx.execute(b)
    assert idx.files==final
    print(max(x)+1,stats)
print(TIP)
for h in (1,2,3,4,8,n):
    execute([i*h//n for i in range(n)])
for name in ['all3.json','cert4.json']:
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    execute(x)
