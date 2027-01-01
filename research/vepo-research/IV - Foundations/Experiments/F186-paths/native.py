from alternatives import Probe, Source, Rejected, advise, limits, verify
from visibility import syntax
from pathlib import Path
from itertools import product
import json
delta="e6ccdf727741e4c264d0cad5f7862b90160929104d2b41d473fe5881995e449c"
r,=json.loads(Path(__file__).with_name('syntax.json').read_text())['results']
assert r['status']=='clean' and r['delta_id']==delta and len(r['files'])==80
paths=sorted(k['path'] for k in r['files'])
calls=[]
def inspect(d,names):
    assert d==delta and len(calls)<20
    calls.append(names)
    return syntax(d,names)
def panel(labels):
    return tuple(tuple(Probe(Source(delta,paths[4*i+j]),not bit) for j,bit in enumerate(row)) for i,row in enumerate(labels))
labels=tuple(product((False,True),repeat=4))
for waves in range(1,5):
    p=panel(labels)
    start=len(calls)
    hint=advise(labels,waves)
    result=verify(p,waves,hint,inspect)
    assert result.passed==tuple((a and b) or (c and d) for a,b,c,d in labels)
    assert result.sources==sum(map(len,calls[start:]))<=limits(len(p),waves)[0]
    print(waves,limits(len(p),waves),repr(hint),result.sources,tuple(map(len,result.batches)),result.passed)
p=panel(((True,False,True,False),)*16)
try:verify(p,4,'0',inspect)
except Rejected as e:print('correct rejection',str(e))
else:raise AssertionError
print('calls',len(calls),list(map(len,calls)))
