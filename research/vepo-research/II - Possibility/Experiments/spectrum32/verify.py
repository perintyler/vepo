from contexts import *
from forest import Law
from select_boxes import base
from indexer import Index,expanded
from source import direct
from model import instance
import json
f,g,off=frozen()
old,new,scopes,ng,r,table,expand=instance(sys.argv[1])
local=direct(old,new)
data=json.loads((base/'relative17'/'answers.json').read_bytes())
labels={(p,x):b for p,x,b in data['labels']}
for t,count,row in json.loads(Path('rows.json').read_bytes()):
    p=Law(**row)
    lo,hi=p.low,p.high
    assert not (lo&~hi or hi&off)
    assert all(any((x>>(a-1)&1) if a>0 else not (x>>(-a-1)&1) for a in c) for c in f for x in (lo,hi))
    blocks=list(components(f,lo^hi))
    assert sorted(abs(value(m,g)) for m in blocks)==p.w
    adverse=lo|sum(m for m in blocks if value(m,g)<0)
    assert value(adverse^hi^lo,g)==p.s
    weights=[abs(value(m,g)) for m in blocks]
    q=t-value(adverse,g)
    ix=Index(weights,q)
    coeff,updates=expanded(weights)
    assert all(ix.root.at(j)==z for j,z in enumerate(coeff))
    assert ix.count==count
    j=ix.count//3
    y=ix.decode(j)
    assert ix.encode(y)==j and ix.decode(ix.count-1-j)^y==(1<<len(weights))-1
    x=adverse^sum(b for i,b in enumerate(blocks) if y>>i&1)
    assert min(value(x,g),value(x^hi^lo,g))>=t
    cells=0
    for path,scope in scopes.items():
        def project(z): return sum(1<<j for j,v in enumerate(scope) if z>>(v-1)&1)
        choices={project(lo)}
        for m in blocks:
            a=project(m)
            if a: choices|={z|a for z in choices}
        assert len({table[path,z] for z in choices})==len(choices)
        for z in choices:
            cells+=1
            if path in data['eligible']: assert labels[path,z]
            else: assert z==0 and old.get(path,b'')==table[path,z]
    assert local(expand(x))
    print('floor',t,'controls',len(weights),'cells',cells,'witness',value(x,g),'index',ix.meter.cells,ix.meter.updates,updates)
