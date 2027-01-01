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
folder=Path(sys.argv[3])
ans=load(base/'dispatch75/answers.json')
policy=dispatch(planner,schedules,spec['volume'],spec['ceiling'])
product=policy.recover(ans['dispatch'],ans['first'],ans['second'])
assert product.identity=='b86fc4720e1e573b607214f972d8aaae862d50c67921450d9caeda7454c122bf'
f=cat.family
paths=_group(f,t)
choices=dict(zip(cat.paths,product.choices))
rows=[]
budget=Budget()
for p in sorted(set(a)|set(b)):
    choices.setdefault(p,[0])
    local=[]
    for x in choices[p]:
        raw=b''.join(r for bit,q in paths[p] for r in q[bool(bit&x)])
        d=distance(_lines(raw),_lines(t.get(p,b'')),budget)
        local.append((d,x,raw))
    for d,x,raw in sorted(local):
        (folder/str(len(rows))).write_bytes(raw)
        rows.append([d,p,x,hashlib.sha256(raw).hexdigest()])
(folder/'keys.json').write_text(json.dumps(rows)+'\n')
print(product.identity,product.volume,len(rows),len(choices),sum(len(xs)>1 for xs in choices.values()),budget)
