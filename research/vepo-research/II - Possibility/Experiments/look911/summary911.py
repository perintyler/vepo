import sys,json
from pathlib import Path
from collections import Counter
r=list(map(json.loads,(Path(__file__).parent/'again.log').read_text().splitlines()))
assert len(r)==15
counts=Counter()
data=Counter()
for a,b in zip(r[:7],r[8:],strict=True):
    assert a['digest']==b['digest']
    print(a['key'],b['counts'],b['odd'][:4])
    counts.update(b['counts'])
    data.update({k:a['work'][k] for k in ['bytes','records','chunks']})
    data.update({'guards':a['guards'],'variable':a['variable']})
print(counts,data)
