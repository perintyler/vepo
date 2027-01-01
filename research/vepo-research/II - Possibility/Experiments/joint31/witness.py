from real import *
from indexer import Index,expanded
from select_boxes import base,Menu
from source import direct,fetch,pins
from line_edits import compile_family
from menus import count_snapshots
from model import instance
from math import log2

idx=json.loads((base/'obligations11'/'sources.json').read_bytes())
old,new=(fetch(idx,sys.argv[2],pins[i]) for i in (0,2))
family=compile_family(old,new)
wide=direct(old,new)
old,new,scopes,ng,r,table,expand=instance(sys.argv[1])
local=direct(old,new)
data=json.loads((base/'relative17'/'answers.json').read_bytes())
labels={(p,x):b for p,x,b in data['labels']}
for tag,g,t,lo,hi,blocks in json.loads(Path('rows.json').read_bytes()):
    gains=[value(x,g) for x in blocks]
    w=list(map(abs,gains))
    adverse=lo|sum(x for x,v in zip(blocks,gains) if v<0)
    q=t-value(adverse,g)
    ix=Index(w,q)
    coeff,updates=expanded(w)
    assert all(ix.root.at(j)==x for j,x in enumerate(coeff))
    print(tag,len(w),ix.count.bit_length()-1,log2(ix.count) if ix.count else None,'work',ix.meter.cells,ix.meter.updates,updates)
    if not ix.count: continue
    j=ix.count//3
    y=ix.decode(j)
    assert ix.encode(y)==j and ix.decode(ix.count-1-j)^y==(1<<len(w))-1
    x=adverse^sum(b for i,b in enumerate(blocks) if y>>i&1)
    assert min(value(x,g),value(x^hi^lo,g))>=t
    cells=0
    if tag=='02hunk':
        assert list(family.gains)==g
        assert count_snapshots(family,Menu(lo,hi,0,0))==1<<(lo^hi).bit_count()
        assert wide(family.materialize(x))
    else:
        assert list(ng)==g
        for p,scope in scopes.items():
            def project(z): return sum(1<<j for j,v in enumerate(scope) if z>>(v-1)&1)
            choices={project(lo)}
            for b in blocks:
                a=project(b)
                if a: choices|={z|a for z in choices}
            assert len({table[p,z] for z in choices})==len(choices)
            for z in choices:
                cells+=1
                if p in data['eligible']: assert labels[p,z]
                elif tag=='frozen': assert z==0 and old.get(p,b'')==table[p,z]
        assert local(expand(x))
    print('cells',cells,'witness',value(x,g),'bound',t)
