from pathlib import Path
import json
from itertools import accumulate
from reads import Source
from witness import Probe
from visibility import syntax
from summaries import Index,plan
home=Path(__file__).resolve().parent
old="e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826"
new="cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012"
def names(root,d,n):
    receipt,=json.loads((root/'syntax.json').read_text())['results']
    assert receipt['status']=='clean' and receipt['delta_id']==d and len(receipt['files'])==n
    return sorted(x['path'] for x in receipt['files'])
paths=names(home.parent/'F194-switch',old,84)
allnew=names(home,new,86)
assert set(paths)<=set(allnew)
calls=[]
def inspect(d,n):
    assert d in (old,new) and len(calls)<26
    calls.append((d[:8],len(n)))
    assert all(s in (paths if d==old else allnew) for s in n)
    return dict.fromkeys(n,False)
def answers(I):return [I.prefix(i) for i in range(85)]
p=tuple(Probe(Source(old,s),i%7==0) for i,s in enumerate(paths))
for mode in ('interval','rotate'):
    I=Index(p,2,mode,inspect)
    P=I.layout
    print(mode,P.peak,P.memberships,len(P.records))
    for idx in ((0,1,42,43,82,83),tuple(range(84))):
        edits={i:Probe(Source(new,paths[i]),not I.panel[i].expected_fault) for i in idx}
        w=I.replace(edits)
        F=Index(I.panel,2,mode,inspect)
        truth=list(accumulate((p.expected_fault for p in I.panel),initial=0))
        assert answers(I)==answers(F)==truth
        assert w.writes==sum(len(P.writes[i]) for i in idx)
        assert len(w.waves)==len({i%42 for i in idx})
        assert I.replace(edits).writes==0
        print('updates',len(idx),w.sources,w.writes,len(w.waves),truth[-1])
print('choice',plan(84,2).mode,'calls',len(calls),calls)
