from select_boxes import *
from indexer import Index
from source import direct,fetch,pins
from line_edits import compile_family
from menus import count_snapshots
from model import instance

idx=json.loads((base/'obligations11'/'sources.json').read_bytes())
old,new=(fetch(idx,sys.argv[2],pins[i]) for i in (0,2))
family=compile_family(old,new)
wide=direct(old,new)
old,new,scopes,ng,r,table,expand=instance(sys.argv[1])
local=direct(old,new)
data=json.loads((base/'relative17'/'answers.json').read_bytes())
labels={(p,x):b for p,x,b in data['labels']}
for tag,pct,g,record,t,k,w in json.loads(Path('arms.json').read_bytes())+json.loads(Path('extra.json').read_bytes()):
    m=Menu(**record)
    optional=[i for i in range(len(g)) if m.optional>>i&1]
    assert [abs(g[i]) for i in optional]==w
    ix=Index(w,t-m.guaranteed)
    b=ix.count.bit_length()-1
    assert b>0
    def embed(i):
        assert 0<=i<1<<b
        return i if i<1<<(b-1) else ix.count-(1<<b)+i
    for i in [0,(1<<b)//3,(1<<(b-1))-1]:
        j=embed(i)
        y=ix.decode(j)
        assert ix.encode(y)==j
        assert ix.decode(embed((1<<b)-1-i))^y==(1<<len(w))-1
    flips=sum(1<<j for j,i in enumerate(optional) if g[i]<0)
    x=m.low|sum(1<<i for j,i in enumerate(optional) if (y^flips)>>j&1)
    assert value(x,g)>=t and value(x^m.optional,g)>=t
    cells=0
    if tag=='02hunk':
        assert list(family.gains)==g
        assert count_snapshots(family,m)==1<<len(w)
        assert wide(family.materialize(x))
    else:
        assert list(ng)==g
        product=1
        for p,scope in scopes.items():
            a,h=[sum(1<<j for j,i in enumerate(scope) if z>>(i-1)&1) for z in (m.low,m.high)]
            images=set()
            for s in range(1<<len(scope)):
                if a&~s or s&~h: continue
                cells+=1
                images.add(table[p,s])
                if p in data['eligible']: assert labels[p,s]
                elif tag=='frozen': assert s==0 and old.get(p,b'')==table[p,s]
            product*=len(images)
        assert product==1<<len(w)
        assert local(expand(x))
    print(tag,pct,len(w),b,cells,value(x,g),t)
