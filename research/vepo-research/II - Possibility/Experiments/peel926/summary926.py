import json
from pathlib import Path
for r in map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()):
 print(r['name'],r['peak'],r['classes'],len(r['groups']))
 for g in r['groups']:
    print(g['count'],g['weight'],[(i,k) for i,k in g['weights'] if k>1])
    for t in ['left','right']:print(t,{k:v for k,v in g[t].items() if k!='rows'})
