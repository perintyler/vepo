from branch import *
from charge import allocate
from pathlib import Path
from line_edits import compile_family,_lines
from synthesis import _group
import json,sys,hashlib
from source import fetch,direct
base=Path(__file__).resolve().parent.parent
spec=json.loads(Path(sys.argv[2]).read_bytes())
idx0=json.loads((base/'obligations11/sources.json').read_bytes())
a,b,t=[fetch(idx0,sys.argv[1],spec[k]) for k in ['old','new','target']]
check=direct(a,b)
f=compile_family(a,b)
paths=_group(f,t)
owner={x:p for p,q in paths.items() for x,_ in q if x}
files={p:sum(x for x in owner if owner[x]==p) for p in sorted(set(owner.values()))}
off={(p,x) for p,x in spec['optional']}
free={p:{x*((m&-m)) for x in spec['offers'][p] if (p,x) not in off} for p,m in files.items()}
ref0=int(next(x for x in (base/'native50/result.txt').read_text().splitlines() if x.startswith('winner 021 ')).split()[2],16)
def load(name): return json.loads((base/name).read_bytes())
flags={}
for folder in ['native50','relative51']:
    for (n,p,x,h),y in zip(load(folder+'/keys.json'),load(folder+'/labels.json'),strict=True):
        if n=='021': assert flags.setdefault((p,x),y)==y
fixed={p for p,m in files.items() if flags[p,ref0&m]}
assert len(fixed)==17 and sum(map(len,free.values()))==296
assert all((ref0&m) in free[p] for p,m in files.items())
bad={p:{x for (s,x),y in flags.items() if p==s and y and p not in fixed} for p in files}
assert all(free[p].isdisjoint(bad[p]) for p in files)
print('base',len(flags),len(fixed),sum(map(len,bad.values())),flush=True)
from catalog import Catalog,Budget,distance,bits,_volume
from itertools import combinations_with_replacement
import resource,math
dest=Path(sys.argv[3])
seen={}
for folder in ['native50','relative51','freeze53',dest]:
    for (n,p,x,h),y in zip(load(Path(folder)/'keys.json'),load(Path(folder)/'labels.json'),strict=True):
        if n=='021': assert seen.setdefault((p,x),(h,y))==(h,y)
    if folder=='freeze53': old=set(seen)
batch=load(dest/'keys.json')
batchset={(p,x) for _,p,x,h in batch}
early={(p,x) for _,p,x,h in load('universe70/keys.json')}
print('overlap',len(batchset&old),len(batchset&early),'new',len(batchset-old),'early pending',len(early-old-batchset))
print('new by file',sorted(Counter(p for p,x in batchset-old).items()))
buy={}
for _,p,x,h in batch:
    if not seen[p,x][1]: buy.setdefault(p,[]).append(x)
def key(p,x):
    return b''.join(row for bit,words in paths[p] for row in words[bool(bit&x)])
offers={}
for p,m in files.items():
    xs=sorted(free[p]|set(buy.get(p,[])))
    assert len(set(key(p,x) for x in xs))==len(xs)
    for x in xs:
        assert seen[p,x]==(hashlib.sha256(key(p,x)).hexdigest(),int(p in fixed))
        if p in fixed: assert x==ref0&m
    offers[p]=[x//(m&-m) for x in xs]
print('menu',sum(map(len,offers.values())),max(map(len,offers.values())))
catalog=Catalog(a,b,t,offers)
front=catalog.solve()
prod=front.best(20)
assert front.products[0].worst==12243
print('catalog',catalog.identity,len(catalog.boxes),front.work)
print('best',prod.worst,prod.volume,prod.identity)
assert prod.volume>=10**12 and prod.worst<=12263
budget=Budget()
extreme=0
for p,row in zip(catalog.paths,prod.choices):
    extreme|=max(row,key=lambda x:distance(_lines(key(p,x)),_lines(t.get(p,b'')),budget))
print('selected',sum(len(row) for row in prod.choices),sum(x not in free[p] for p,row in zip(catalog.paths,prod.choices) for x in row))
for i in sorted({0,prod.volume//2,prod.volume-1,prod.encode(extreme)}):
    m=prod.decode(i)
    assert prod.encode(m)==i
    out=f.materialize(m)
    assert check(out)
    assert all(out.get(p,b'')==key(p,m&group) for p,group in files.items())
    d=sum(distance(_lines(out.get(p,b'')),_lines(t.get(p,b'')),budget) for p in sorted(t.keys()|out.keys()))
    assert d<=prod.worst and (m!=extreme or d==prod.worst)
    print('address',i,d)
print('budget',budget)
assert len(batchset)==sum(map(len,buy.values()))==83
# Reject the least expensive two in each file allocation, ties by rank.
work=Counter()
points=[]
for lost in combinations_with_replacement(sorted(buy),2):
    delta=Counter(lost)
    if any(delta[p]>len(buy[p]) for p in delta): continue
    banned={(p,x) for p,k in delta.items() for x in buy[p][:k]}
    domains=tuple(sum(1<<i for i,x in enumerate(xs) if (p,x) not in banned) for p,xs in zip(catalog.paths,catalog.variants))
    best=max(v for d,v,_ in _volume(domains,catalog.boxes,catalog.costs,work) if catalog.constant+d<=12263)
    points.append((best,lost))
    assert len(points)<=118
print('worst',len(points),min(points),work)
assert min(points)[0]==1014438297600
print('rss',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,file=sys.stderr)
