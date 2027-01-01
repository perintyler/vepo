from pathlib import Path
from collections import Counter
import json
data=[json.loads(l[5:]) for l in Path(__file__).with_name('main.log').read_text().splitlines() if l.startswith('case ')]
assert len(data)==24
print("total",*[sum(d[j] for d in data) for j in (2,3)],sum(5+min(d[2],8) for d in data))
for j in range(5,9):
    w=Counter()
    for d in data:w.update(d[j])
    print(dict(w))
