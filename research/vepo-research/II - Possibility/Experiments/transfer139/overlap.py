from pathlib import Path
from collections import Counter
import json
from itertools import combinations
data=json.loads(Path(__file__).with_name('results.json').read_bytes())
for t,row in data.items():
    print(t,row['refs'],row['dictionary'].get('lower'),row['dictionary'].get('minimum'),row['dictionary'].keys(),len(row['patterns']))
for u,v in combinations(data,2):
    a,b=(set(data[i]['files']) for i in (u,v))
    c,d=(Counter(map(tuple,data[i]['patterns'])) for i in (u,v))
    print(u,v,len(a&b),len(a|b),(c&d).total(),(c|d).total())
for dropped in [None,*data]:
    left=[d for i,d in data.items() if i!=dropped]
    print('without',dropped,len(left),sum('total' in d['default'] for d in left),sum('total' in d['combined'] for d in left))
