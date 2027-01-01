from directed import prepare, verify
from visibility import syntax
from witness import Probe,Rejected
from reads import Source
from pathlib import Path
import json
delta="360638ba90aab7c572d4044741de60c7a18cdbf092f04f69835c5a90d1ba8c81"
r,=json.loads(Path(__file__).with_name('syntax.json').read_text())['results']
assert r['status']=='clean' and r['delta_id']==delta and len(r['files'])==82
paths=sorted(k['path'] for k in r['files'])
calls=[]
def inspect(d,names):
    assert d==delta and len(calls)<20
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
    assert a.hint.startswith('1000' if case=='exception' else '0')
    assert len(a.batches)==(2 if case=='drop' else 1)
    assert z.passed==(False,)*44 and len(z.batches)<=3
    print(case,a.hint,tuple(map(len,a.batches)),tuple(map(len,z.batches)),a.sources,z.sources,list(map(len,calls[start:])))
try:verify(make({10}),'0'*42,inspect)
except Rejected as e:print('wrong hint',str(e))
else:raise AssertionError
print('calls',len(calls),list(map(len,calls)))
