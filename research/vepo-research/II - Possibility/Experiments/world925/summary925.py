import json
from pathlib import Path
E=Path(__file__).parent
def load(f):return {r['key']:r for r in map(json.loads,(E/f).read_text().splitlines())}
co=load('../routes920/main.log')
for name in ['unix','both']:
    print(name)
    data=load(name+'.log')
    assert len(data)==7
    for key,r in data.items():
        if r['stage']!='done':
            print(key,r['stage'],r.get('error'))
            continue
        d,k,n,s,t=r['prior']
        if name=='both':
            a=co[key]
            d,k,n,s,t=a['distance'],a['peak'],a['volume'],a['size']['value'],a['old']['value']
        if d==r['distance'] and k==r['peak']:
            assert n>=r['volume'] and s<=r['size']['value'] and t<=r['old']['value']
        print(key,r['distance']-d,k,r['peak'],n/r['volume'],r['size']['value']-s,r['old']['value']-t,r['size']['count'],r['old']['count'])
