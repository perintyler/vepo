from pathlib import Path
import json
from permutation import recover
from visibility import syntax
from reads import Source
from witness import Probe
here=Path(__file__).resolve().parent
head="2e5cf1691e5722492ba25175913d698c0608424a649b5af195c7125305d4adf0"
receipt,=json.loads((here/'syntax.json').read_text())['results']
assert receipt['status']=='clean' and receipt['delta_id']==head and len(receipt['files'])==88
paths=sorted(f['path'] for f in receipt['files'])[:81]
calls=[]
def inspect(delta,names):
    assert delta==head and len(calls)<40
    calls.append(len(names))
    return syntax(delta,names)
truth=inspect(head,tuple(paths[:64])) | inspect(head,tuple(paths[64:]))
assert not any(truth.values())
for p in [tuple(range(9)),tuple(reversed(range(9))),(2,6,0,8,5,1,3,7,4),(None,)*9]:
    panel=tuple(tuple(Probe(Source(head,paths[9*i+j]),p[i]==j) for j in range(9)) for i in range(9))
    pos=len(calls)
    r=recover(panel,trusted_permutation=True,inspect=inspect)
    actual=tuple(tuple(j for j,z in enumerate(row) if truth[z.source.path]!=z.expected_fault) for row in panel)
    assert r.sources==sum(calls[pos:])<=36
    if p[0] is None:
        assert not any(actual) and r.columns==tuple(range(9))
    else:
        assert actual==tuple((j,) for j in r.columns)
    print(p,r.columns,r.sources,len(r.batches),calls[pos:])
print(len(calls))
