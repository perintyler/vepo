from pathlib import Path
from collections import Counter
import json
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==28
for flag in [False,True]:
    s=Counter()
    for z in rows:
        if z['combined']!=flag:continue
        a=z['audit']
        for k in ['boundaries','images','versions']:s[k]+=a[k]
        for k in ['single','shared','queries','common','disjoint']:s[k]+=z['proof'].get(k,0)
        for k in ['visits','logical','source_bytes','materialized']:s[k]+=a['work'][k]
        for mode in z['views']:
            for k in ['parses','active','unsupported','records','source_bytes']:
                s[mode+k]+=z['views'][mode].get(k,0)
        print(z['key'],flag,z['tag'],a['boundaries'],a['versions'],z['prices'],z['example'])
    print(flag,s)
