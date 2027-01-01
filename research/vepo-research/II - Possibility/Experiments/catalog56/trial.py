from pathlib import Path
from catalog import Catalog
from line_edits import compile_family
from synthesis import _group
from alignment import Budget,distance
import sys,json,hashlib
base=Path(__file__).resolve().parent.parent
sys.path.extend([str(base/'direct54'),str(base/'obligations11')])
import oracle
from source import direct
a,b,t=oracle.snapshots(sys.argv[1])
f=compile_family(a,b)
check=direct(a,b)
paths=_group(f,t)
seen=oracle.audit()
oracle.primary={(p,x) for n,p,x,h in oracle.load('native50/keys.json') if n=='021'}
prior=[l.split() for l in (base/'volume55/real.txt').read_text().splitlines() if l[0].isdigit()]
assert len(prior)==66
for ext in (False,True):
    pool=oracle.menus(a,b,seen,ext)
    offers={}
    for p,q in paths.items():
        group=sum(b for b,_ in q)
        if not group: continue
        low=(group&-group).bit_length()-1
        choices=[]
        for (s,x),(h,flag,digest) in seen.items():
            if s!=p: continue
            w=b''.join(row for bit,words in q for row in words[bool(x&bit)])
            assert hashlib.sha256(w).hexdigest()==h
            if w in pool[p]: choices.append(x>>low)
        assert len(choices)==len(pool[p])
        offers[p]=sorted(choices)
    z=Catalog(a,b,t,offers)
    if ext:
        spec=dict(old='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b',new='d6036f206787580a4b0f6d8548b43e1579589ecf',target='20e95f5c848fc0a6a76b78eba51c3ac53ff69f94',identity=z.identity,offers=offers)
        manifest=Path(sys.argv[2])
        if manifest.exists(): assert spec==json.loads(manifest.read_bytes())
        else: manifest.write_text(json.dumps(spec,indent=1,sort_keys=True)+'\n')
    front=z.solve()
    print('catalog',ext,z.identity,len(z.boxes),z.budget,front.work,flush=True)
    for i in range(33):
        x=front.best(i)
        assert x.volume==int(prior[i+33*ext][2]) and x.worst==int(prior[i+33*ext][1])
    assert front.best(None).volume==[16212958658533785600,3049499543385064418763079680000000000][ext]
    budget=Budget()
    for i in [20,32]:
        menu=front.best(i)
        print(i,menu.worst,menu.volume,menu.identity,flush=True)
        for j in (0,menu.volume//2,menu.volume-1):
            k=menu.decode(j)
            assert menu.encode(k)==j
            out=z.family.materialize(k)
            assert check(out)
            assert all(out.get(p,b'') in ws for p,ws in pool.items())
            score=sum(distance(oracle.rows(out.get(p,b'')),oracle.rows(t.get(p,b'')),budget) for p in sorted(pool.keys()|t.keys()))
            assert score<=menu.worst
            print('address',j,score,hex(k),flush=True)
    if ext:
        prod=front.best(20)
        varying=prod.decode(0)^prod.decode(prod.volume-1)
        bit=varying&-varying
        for on,off in [(bit,0),(0,bit)]:
            pin=z.solve(on=on,off=off)
            level=prod.worst-pin.products[0].worst
            hit=pin.best(level)
            print('restricted',on.bit_length(),off.bit_length(),hit.worst,hit.volume,pin.work,flush=True)
            assert hit.volume<=prod.volume
            assert all(not (x&off or on&m&~x) for m,vs in zip(hit.groups,hit.choices) for x in vs)
