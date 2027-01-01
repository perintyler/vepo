from dispatch import *
from source import direct,fetch
from synthesis import _group
from alignment import Budget,distance
from line_edits import _lines
import sys,hashlib
base=Path(__file__).resolve().parent.parent
def load(p):return json.loads(Path(p).read_bytes())
spec=load(sys.argv[2])
idx=load(base/'obligations11/sources.json')
a,b,t=[fetch(idx,sys.argv[1],spec[k]) for k in ('old','new','target')]
cat=Catalog(a,b,t,spec['offers'])
schedules=spec['schedules']
optional=sorted({tuple(k) for row in schedules for k in row})
planner=Planner(cat,optional,expected=spec['identity'])
policy=dispatch(planner,schedules,spec['volume'],spec['ceiling'])
ans=load(base/'dispatch75/answers.json')
product=policy.recover(policy.identity,ans['first'],ans['second'])
byfile={}
for _,p,x,h in load(base/'contexts76/keys.json'):byfile.setdefault(p,[]).append(x)
names,ds,_=load('events.json')
addresses=load('addresses.json')
for row,address in zip(load('suite.json'),addresses,strict=True):
    mask=product.decode(address)
    assert product.encode(mask)==address
    assert mask==sum(xs[row[names.index(p)]] if len(xs)>1 else xs[0] for p,xs in byfile.items())
print(product.identity,product.volume,len(addresses))
