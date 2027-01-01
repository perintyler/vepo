import sys
from pathlib import Path
import balanced
assert Path(balanced.__file__).resolve().parent==Path(__import__("os").environ["PYTHONPATH"]).resolve()
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'joint31'))
from topology import instances
from real import components,value
from indexer import Index,expanded
from select_boxes import base,Menu
from source import direct,fetch,pins
from line_edits import compile_family
from menus import count_snapshots
from model import instance
import json,math

idx=json.loads((base/'obligations11'/'sources.json').read_bytes())
old,new=(fetch(idx,sys.argv[2],pins[i]) for i in (0,2))
family=compile_family(old,new)
wide=direct(old,new)
old,new,scopes,ng,r,table,expand=instance(sys.argv[1])
local=direct(old,new)
data=json.loads((base/'relative17'/'answers.json').read_bytes())
labels={(p,x):b for p,x,b in data['labels']}
frames={tag:(f,g,off) for tag,f,g,off in instances()}
for tag,pct,t,count,(lo,hi) in json.loads((root/'cyclic35'/'final.json').read_bytes())+json.loads((root/'cyclic35'/'extra.json').read_bytes()):
    f,g,off=frames[tag]
    menu=balanced.balanced(g,f,t,off=off)
    assert (menu.low,menu.high,menu.count)==(lo,hi,count)
    j=count//3
    decoded=menu.decode(j)
    assert menu.encode(decoded)==j and menu.decode(count-1-j)==decoded^lo^hi
    assert not (lo&~hi or hi&off)
    assert all(any((x>>(a-1)&1) if a>0 else not (x>>(-a-1)&1) for a in c) for c in f for x in (lo,hi))
    blocks=list(components(f,lo^hi))
    gains=[value(b,g) for b in blocks]
    w=list(map(abs,gains))
    adverse=lo|sum(b for b,v in zip(blocks,gains) if v<0)
    q=max(0,t-value(adverse,g))
    coeff,updates=expanded(w)
    assert sum(coeff[q:len(coeff)-q])==count
    print(tag,pct,len(w),count.bit_length()-1,math.log2(count),updates)
    try:
        ix=Index(w,q)
        assert all(ix.root.at(j)==z for j,z in enumerate(coeff))
        assert ix.count==count
        j=count//3
        y=ix.decode(j)
        assert ix.encode(y)==j and ix.decode(count-1-j)^y==(1<<len(w))-1
        print('index',ix.meter.cells,ix.meter.updates)
    except OverflowError as ex:
        print('index abstain',ex)
        raise
    x=adverse^sum(b for i,b in enumerate(blocks) if y>>i&1)
    assert min(value(x,g),value(x^hi^lo,g))>=t
    assert decoded==x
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
    print('witness',cells,value(x,g),t)
