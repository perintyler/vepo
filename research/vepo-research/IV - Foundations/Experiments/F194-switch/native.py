from switch import prepare,verify
from visibility import syntax
from witness import Probe
from reads import Source
from pathlib import Path
import json
base=Path(__file__).resolve().parent
delta="360638ba90aab7c572d4044741de60c7a18cdbf092f04f69835c5a90d1ba8c81"
r,=json.loads((base.parent/'F191-directed'/'syntax.json').read_text())['results']
assert r['status']=='clean' and r['delta_id']==delta and len(r['files'])==82
paths=sorted(k['path'] for k in r['files'])
calls=[]
def inspect(d,names):
    assert d==delta and len(calls)<22
    calls.append(names)
    return syntax(d,names)
def make(active):
    x=[(False,i in active,(i%2==0),False) for i in range(44)]
    return tuple(tuple(Probe(Source(delta,paths[(i+j*44)%82]),not a) for j,a in enumerate(row)) for i,row in enumerate(x))
for case,active in [('zero',{0,1}),('drop',{10}),('exception',{2,5})]:
    p=make(active)
    start=len(calls)
    a=prepare(p,inspect)
    z=verify(p,a.hint,inspect)
    assert a.hint=='0'*22
    assert sum(map(len,a.batches))==44
    assert z.passed==(False,)*44 and len(z.batches)==3
    print(case,a.hint,tuple(map(len,a.batches)),tuple(map(len,z.batches)),a.sources,z.sources,list(map(len,calls[start:])))
delta="e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826"
r,=json.loads((base/'syntax.json').read_text())['results']
assert r['status']=='clean' and r['delta_id']==delta and len(r['files'])==84
paths=sorted(k['path'] for k in r['files'])
rows=[tuple(bool((i+3)>>j&1) for j in range(4)) for i in range(21)]
p=tuple(tuple(Probe(Source(delta,paths[4*i+j]),not bit) for j,bit in enumerate(row)) for i,row in enumerate(rows))
a=prepare(p,inspect)
z=verify(p,a.hint,inspect)
assert z.passed==tuple((u and v) or (w and y) for u,v,w,y in rows)
print('odd',a.hint,tuple(map(len,a.batches)),tuple(map(len,z.batches)),a.sources,z.sources,z.passed)
print('calls',len(calls),list(map(len,calls)))
