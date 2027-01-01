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
from encode import inverse
names=sorted(p for p in byfile if len(byfile[p])>1)
for tag in ['1','10000']:
    code=load('code'+tag+'.json')
    samples=load('samples'+tag+'.json')
    for i,row in samples:
        mask=sum(xs[row[names.index(p)]] if len(xs)>1 else xs[0] for p,xs in byfile.items())
        x=product.encode(mask)
        assert product.decode(x)==mask and inverse(code['first'],code['donors'],row)==i
    print('checked',tag,len(samples),product.identity)
