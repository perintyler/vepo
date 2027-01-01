import json
from pathlib import Path
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==7
for r in rows:
    print(r['key'],r['lower'],r['peak'],r.get('semantic'),len(r.get('splits',[])),r.get('candidates'),r.get('width'),r.get('screen',{}).get('direct'),r.get('error'))
    if 'solution' in r:print('solution',len(r['solution']),sum(map(len,r['solution'])))
