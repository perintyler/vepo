from test_atomic import compare,Counter
from pathlib import Path
import json
e=Path(__file__).resolve().parent
def load(name):return json.loads((e/(name+'.json')).read_bytes())
a,b,r,ref=map(load,['cached','checked','real','../precedence145/raw'])
assert r=={'513':a['513']}
assert len(a)==len(b)==16
print('tiny',compare())
for tag,v in a.items():
    val=v['plan']['upper'],v['total']
    assert val==(b[tag]['peak'],b[tag]['total']) and b[tag]['verified']
    assert val<=tuple(ref[tag]['best'])
    print(tag,v['method'],len(v['batches']),max(map(len,v['batches'])),val,ref[tag]['best'],v['work']['states'],b[tag]['work']['states'])
for d in [a,b]:
    for key in ('work','peak_work','observer','construction'):
        print(key,sum((Counter({k:v for k,v in row.get(key,{}).items() if k!='width' and type(v)==int}) for row in d.values()),Counter()))
print('prior',sum((Counter(row.get('prior',{}).get('insertion',{})) for row in a.values()),Counter()))
