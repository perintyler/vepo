from pathlib import Path
from collections import Counter
from itertools import combinations_with_replacement
import sys,hashlib,json
from acquisition import Catalog,Planner,inclusion
from line_edits import compile_family
from synthesis import _group
from alignment import Budget,distance
base=Path(__file__).resolve().parent.parent
sys.path.extend([str(base/'direct54'),str(base/'obligations11')])
import oracle
from source import direct
a,b,t=oracle.snapshots(sys.argv[1])
f=compile_family(a,b)
check=direct(a,b)
seen=oracle.audit()
oracle.primary={(p,x) for n,p,x,h in oracle.load('native50/keys.json') if n=='021'}
public=seen.copy()
extras=oracle.load('freeze53/keys.json')[-170:]
for _,p,x,h in extras: public[p,x]=h,False,None
pool=oracle.menus(a,b,public,True)
optional=[]
offers={}
observed=set()
paths=_group(f,t)
bylabel={}
for p,q in paths.items():
    group=sum(b for b,_ in q)
    if not group: continue
    low=(group&-group).bit_length()-1
    choices=[]
    for (s,x),(h,flag,digest) in seen.items():
        if s!=p: continue
        w=b''.join(row for bit,words in q for row in words[bool(x&bit)])
        assert hashlib.sha256(w).hexdigest()==h
        if w in pool[p]:
            choices.append(x>>low)
            bylabel[p,x]=pool[p].index(w)
    assert len(choices)==len(pool[p])
    offers[p]=sorted(choices)
    for _,s,x,h in extras:
        if p==s:
            optional.append((p,x>>low))
            if not seen[p,x][1]: observed.add((p,x>>low))
assert len(optional)==170 and len(observed)==166
cat=Catalog(a,b,t,offers)
plan=Planner(cat,optional)
spec=dict(old='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b',new='d6036f206787580a4b0f6d8548b43e1579589ecf',target='20e95f5c848fc0a6a76b78eba51c3ac53ff69f94',identity=plan.identity,offers=offers,optional=sorted(map(list,optional)))
manifest=Path(sys.argv[2])
if manifest.exists(): assert json.loads(manifest.read_bytes())==spec
else: manifest.write_text(json.dumps(spec,indent=1,sort_keys=True)+'\n')
print('manifest',plan.identity,len(cat.boxes),cat.budget,flush=True)
ref={(p,b):v for p,b,v in json.loads(next(x[11:] for x in (base/'support63/result.txt').read_text().splitlines() if x.startswith('per option ')))}
minimum,S=inclusion([(1<<len(r))-1 for r in cat.variants],cat.boxes,cat.costs,20,Counter())
assert minimum+cat.constant==12243
assert len(bylabel)==466
for i,p in enumerate(cat.paths):
    for j,x in enumerate(cat.variants[i]):
        assert S[i][j]==ref[p,1<<bylabel[p,x]],(p,j)
budget=Budget()
def inspect(product):
    m=product.decode(product.volume//2)
    assert product.encode(m)==product.volume//2
    tree=cat.family.materialize(m)
    assert check(tree)
    assert all(tree.get(p,b'') in ws for p,ws in pool.items())
    price=sum(distance(oracle.rows(tree.get(p,b'')),oracle.rows(t.get(p,b'')),budget) for p in sorted(pool.keys()|t.keys()))
    assert price<=product.worst
    print('midpoint',product.volume,price,product.identity)
for F in range(3):
    w={}
    batch=plan.plan(10**12,extra=20,failures=F,work=w)
    print('batch',F,len(batch.keys),batch.count,batch.identity,w,flush=True)
    assert len(batch.keys)==[74,82,93][F]
    assert batch.count==[1059124494712,35582254736,570753024][F]
    order={}
    for k in batch.keys: order.setdefault(k[0],[]).append(k)
    hit=0
    worst=None
    for attack in combinations_with_replacement(sorted(order),F):
        loss=Counter(attack)
        if any(loss[p]>len(order[p]) for p in attack): continue
        live=[k for p,r in order.items() for k in r[loss[p]:]]
        prod=batch.recover(batch.identity,live)
        assert prod.volume>=10**12 and prod.worst<=12263
        hit+=1
        if worst is None or prod.volume<worst.volume: worst=prod
    print('all scenarios',hit,worst.volume)
    inspect(worst)
    positives=sorted(set(batch.keys)&observed)
    prod=batch.recover(batch.identity,positives)
    print('observed negatives',len(batch.keys)-len(positives),'recovered',bool(prod),flush=True)
    if prod: inspect(prod)
    if F==2:
        out=Path(sys.argv[3])
        out.write_text(json.dumps(dict(plan=batch.identity,positives=positives),indent=1)+'\n')
