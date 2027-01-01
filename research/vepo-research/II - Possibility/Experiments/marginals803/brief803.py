import json
from pathlib import Path
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'panel.log').read_text().splitlines()]
tot=Counter()
for row in rows:
    if row.get('unknown'):
        print(row['key'],row['unknown'])
        continue
    b=row['baseline'].get('block',0)
    a=row['work'].get('block',0)
    assert a==b*2
    f=row['flexible']
    print(row['key'],row['v'],row['ties'],len(row['optional']),row['lockedin'],f,row['maxgap'],a,row.get('forced'),row.get('row'),len(row.get('dependencies',[])))
    if 'row' in row:print('joint',row['absent'],row['dependencies'][:4])
    tot.update(dict(cases=1,both=a,one=b,rerun=b*f,flexible=f,strict=row['strict'],opt=len(row['optional']),states=row['work'].get('states',0),offers=row['work'].get('offers',0),labels=row['work'].get('broadcast',0)))
print(len(rows),dict(tot))
