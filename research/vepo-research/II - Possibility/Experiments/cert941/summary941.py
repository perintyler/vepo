from pathlib import Path
import json
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==3
print(rows[0])
for r in rows[1:]:
    a=r['audit']
    print(r['length'],a['boundaries'],a['images'],a['versions'],a['work']['logical'],a['work']['source_bytes'],
          r['proof']['single'],r['proof']['shared'],r['views']['--unix'].get('unsupported',0),
          r['views']['--nonunix'].get('unsupported',0),r['example'])
