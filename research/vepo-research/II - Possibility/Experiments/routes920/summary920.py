import json
from pathlib import Path
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==7
for r in rows:
    d,k,n,s,t=r['prior']
    print(r['key'],r['stage'],r.get('error'),d,r.get('distance'),k,r.get('bound'),r.get('volume'))
    if r['stage']=='done':
        print('ratio',n/r['volume'],'increments',r['size']['value']-s,r['old']['value']-t,'ties',r['size']['count'],r['old']['count'],'batches',len(r['size']['steps']),len(r['old']['steps']))
