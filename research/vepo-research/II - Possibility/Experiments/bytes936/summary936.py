import json
from pathlib import Path
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==2
for r in rows:
    a=r['audit']
    print(r['key'],r['ids'],r['cap'],r['length'],r['negative'])
    print(a['boundaries'],a['images'],a['versions'],a['work']['logical'],a['work']['source_bytes'],r['proof']['single'],r['proof']['shared'])
