from pathlib import Path
import json
for l in (Path(__file__).parent/'main.log').read_text().splitlines():
    r=json.loads(l)
    print(r['key'],r['d'],r.get('k'),r.get('m'),r.get('n'),r.get('bill'),r.get('unknown'))
    if 'lo' in r:
        print('range',r['lo'],r['hi'],r['card']/r['n'],r['left']==r['n'],r['right']==r['n'])
        print('ops',r['extrema'].get('pairs'),r['extrema'].get('entries'))
