from pathlib import Path
import json
p=Path(__file__).parent
s=json.loads((p/'native.log').read_text())
C=json.loads(next(l[7:] for l in (p.parent/'seedless662/batch.log').read_text().splitlines() if l.startswith('result [[16, 0],')))[1]
assert sorted([sorted(s['options'][i] for i in c) for c in s['cuts']])==C
assert s|{'rank':41850,'unrestricted':True}==json.loads((p/'other.log').read_text())
assert s['status']=='verified' and s['count']==152543250<<1088
assert len(s['retained'])==500 and len(s['changes'])==143
assert len(s['omitted_violations'])==277 and not s['source']['failed']
print('checked',s['mapping'],s['source']['image'])
