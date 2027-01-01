from pathlib import Path
import json,offline
from reads import Source
from visibility import syntax
from calibration import plan
here=Path(__file__).resolve().parent
head="980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7"
receipt,=json.loads((here/'syntax.json').read_text())['results']
assert receipt['status']=='clean' and receipt['delta_id']==head and len(receipt['files'])==94
paths=sorted(f['path'] for f in receipt['files'])[:90]
assert len(set(paths))==90
calls=[]
for names in (paths[:64],paths[64:]):
    assert len(calls)<10
    calls.append(len(names))
    flags=syntax(head,tuple(names))
    assert set(flags)==set(names) and not any(flags.values())
print('syntax',calls)
pool=tuple(Source(head,p) for p in paths)
for b in (0,32,90,180):
    print('simulated counts',b,plan(90,9,b,2),offline.test(pool,9,b,pool[23],223))
print('states',offline.ops)
