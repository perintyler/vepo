from pathlib import Path
import json
from grid import matching,union
rows=(5,5,6,6,9,9,10,10)
def cols(a):return union(r for i,r in enumerate(rows) if a>>i&1)
def optimal(a):return 8+cols(a).bit_count()-len(matching([r for i,r in enumerate(rows) if a>>i&1]))
options=[optimal(a) for a in range(256)]
def extra(a,s):
    early=cols(a&s)
    return (early&12).bit_count()+(cols(a&~s)&~early&3).bit_count()
front=[]
for s in range(256):
    y=[8+extra(a,s) for a in range(256)]
    front.append((max(y),max(v-x for v,x in zip(y,options)),sum(y),s))
print('min worst, regret, sum, mask',min(front))
print('best aggregate',min((z,x,y,s) for x,y,z,s in front))
print('two',front[-1])
print('certificate sum',sum(options))
def read(p):
    rows=json.loads(p.read_text())
    result=[]
    for e in rows:
        a=e['active']
        z=e['result']['two']
        assert z['probes']==8+extra(a,255)
        assert e['oracle']==options[a]
        assert z['reports']==[o['report'] for o in e['observed']]
        result.append((a,e['missing'],z['probes'],z['calls'],z['parses']))
    return result
base=Path(__file__).parent
assert read(base/'payload1.json')==read(base/'payload2.json')
