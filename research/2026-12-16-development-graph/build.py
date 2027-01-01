"""Build an offline view from archived observations only. No candidate code is loaded."""
import json, hashlib, itertools
from pathlib import Path
here=Path(__file__).resolve().parent
lab=here.parent/'2026-12-16-graph-lab/rollback.json'
raw=lab.read_bytes()
data=json.loads(raw)
rows=data['rows']
assert __debug__ and len(rows)==16
for k,row in rows.items():
    panels=['summary','forecast']
    if 'A' in k: panels+=['compare-1','compare-2']
    if 'B' in k: panels+=['trend-1','trend-2']
    got=sorted((p,x) for p,names in row['trips'] for x in names)
    assert got==sorted(itertools.product(range(1+int('C' in k)),panels))
    assert len(row['trips'])==row['requests']
    for c,(name,off,on) in data['changes'].items():
        assert row['files'][name+'.py']==hashlib.sha256(('value = '+repr(on if c in k else off)+'\n').encode()).hexdigest()
orders=[''.join(p) for p in itertools.permutations('ABCD')]
def passing(order,limit):
    return all(rows[''.join(sorted(order[:i]))]['requests']<=limit for i in range(1,5))
assert set(k for k,r in rows.items() if r['requests']>8)=={'ABC'}
counts={k:sum(passing(o,k) for o in orders) for k in (5,6,8,12)}
assert counts[8]==18 and counts[5]==0 and counts[12]==24
evidence=dict(base=data['base'],archive=hashlib.sha256(raw).hexdigest(),revision=data['vepo'],rows=rows,orders=orders)
(here/'explore.html').write_text((here/'template.html').read_text().replace('/*ARCHIVE*/',json.dumps(evidence,separators=(',',':')).replace('<',r'\u003c')))
print('Verified panel coverage and archived source choices for 16 states. Orders within budget',counts)
