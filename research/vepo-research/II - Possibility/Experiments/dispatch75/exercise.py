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
work={}
policy=dispatch(planner,schedules,spec['volume'],spec['ceiling'],work=work)
print('result',work,flush=True)
print(policy.identity,policy.first,len(policy.switch))
seen={}
for folder in ['native50','relative51','freeze53','native72']:
    for (n,p,x,h),y in zip(load(base/folder/'keys.json'),load(base/folder/'labels.json'),strict=True):
        if n=='021':assert seen.setdefault((p,x),(h,y))==(h,y)
f=cat.family
paths=_group(f,t)
fixed=set()
for p,g,row in zip(cat.paths,cat.groups,cat.variants,strict=True):
    distinct=set()
    for x in row:
        h,y=seen[p,x]
        raw=b''.join(r for bit,q in paths[p] for r in q[bool(bit&x)])
        assert hashlib.sha256(raw).hexdigest()==h and raw not in distinct
        distinct.add(raw)
        if y:
            assert len(row)==1 and (p,x//(g&-g)) not in optional
            fixed.add(p)
assert len(fixed)==17
print('verified',sum(map(len,cat.variants)),len(fixed))
budget=Budget()
direct_check=direct(a,b)
for i,missing in enumerate([(),policy.first[:2],policy.first[::2],policy.first[-2:]]):
    first=[k for k in policy.first if k not in missing]
    remaining=policy.next_batch(policy.identity,first)
    assert len(remaining)==77
    assert set(remaining)|set(policy.first)==set(map(tuple,schedules[int(i>0)]))
    if not i:
        Path(sys.argv[3]).write_text(json.dumps(dict(dispatch=policy.identity,first=first,second=remaining),sort_keys=True)+'\n')
    result=policy.recover(policy.identity,first,remaining)
    assert result.volume>=10**12 and result.worst<=12263
    for p,g,row in zip(cat.paths,cat.groups,result.choices,strict=True):
        for x in row:
            k=p,x//(g&-g)
            assert k not in optional or k in first+list(remaining)
    for address in [0,result.volume//2,result.volume-1]:
        mask=result.decode(address)
        assert result.encode(mask)==address
        tree=f.materialize(mask)
        assert direct_check(tree)
        d=sum(distance(_lines(tree.get(p,b'')),_lines(t.get(p,b'')),budget) for p in sorted(tree.keys()|t.keys()))
        assert d<=result.worst
        for p,g in zip(cat.paths,cat.groups):
            h,y=seen[p,g&mask]
            assert hashlib.sha256(tree.get(p,b'')).hexdigest()==h and bool(y)==(p in fixed)
    print('trial',i,result.volume,result.worst,result.identity)
print(budget)
