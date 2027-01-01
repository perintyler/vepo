import json
from pathlib import Path
from collections import Counter
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==8
s=Counter()
for r in rows[1:]:
    print(r['key'],r['summary'],r['work']['tokens'])
    for k,v in r['summary'].items():
        if k.startswith('max'):s[k]=max(s[k],v)
        else:s[k]+=v
    s.update(tokens=r['work']['tokens'],bytes=r['parse']['source_bytes'],records=r['parse']['records'])
print(s)
