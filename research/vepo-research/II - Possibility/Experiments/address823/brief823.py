from pathlib import Path
from collections import Counter
import json
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if r.get('unknown'):print('unknown',r['key'],r['unknown'])
    w=Counter(r['solve']);s=Counter(r['select'])
    print(r['key'],r.get('n'),w['pairs'],w['block'],w['shift'],r['checked'],[a['bill'] for a in r['answers']])
    tot.update(dict(done=int('n' in r),n=r.get('n',0),face=w['pairs'],tail=w['block'],support=w['support_words'],shift=w['shift'],intersect=w['intersect'],access=s['recovery'],check=r['checked'],splits=s['block']))
print(dict(tot))
