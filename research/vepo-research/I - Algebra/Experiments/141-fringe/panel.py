from collections import Counter
from shape import _trie,minimum
from fringe import Children,bounded
from git_replay import Index,fold,TIP,snapshot
from verify_prices import history
import json
from pathlib import Path

class Live(Index):
    def __init__(self):
        super().__init__()
        self.d=Children()

    def change(self,p,v):
        delta=int(v is not None)-int(p in self.files)
        super().change(p,v)
        if delta:self.d.after_change(p,delta,self.counts)

jobs,edges,p=history()
n=len(jobs)
final=snapshot(TIP)
def execute(x):
    index=Live()
    stats=Counter()
    for phase in sorted(set(x)):
        b=fold([e for i,j in enumerate(jobs) if x[i]==phase for e in j],Counter())
        ins=dict(b.inputs)
        e=set(b.roots)-ins.keys()
        stats['full']+=len(_trie(index.files.keys()|e))
        stats['v']+=len(ins)
        z=bounded(ins,e,index.d,stats)
        assert z.size(ins)==minimum(ins,e,index.files).size(ins)
        def count(p):
            return index.counts[p] if p else len(index.files)
        assert z.proves(ins,e,index.files.get,count)
        stats['q']+=z.size(ins)-len(ins)
        assert index.execute(b)
        # Independent structural audit
        full=_trie(index.files)
        assert {a:set(index.d(a)) for a in index.d.head}=={a:set(bs) for a,bs in full.items() if bs}
        assert set(index.d.links)==set(full)-{b''}
    assert index.files==final
    assert stats['visits']<=4*stats['guard']
    print(max(x)+1,stats,index.d.work)
print(TIP)
for h in (1,2,3,4,8,n):
    execute([i*h//n for i in range(n)])
for name in ['all3.json','cert4.json']:
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    execute(x)
