from pathlib import Path
import sys,hashlib
base=Path(__file__).resolve().parent.parent
sys.path.extend(str(base/k) for k in ('certcost57','volume55','direct54','obligations11'))
from dp import *
from menus import volume
from source import direct
import oracle
D,V=12263,10**12
def prepare(root):
    a,b,t=oracle.snapshots(root)
    check=direct(a,b)
    seen=oracle.audit()
    oracle.primary={(p,x) for n,p,x,h in oracle.load('native50/keys.json') if n=='021'}
    rows=oracle.load('freeze53/keys.json')
    assert len(rows)==308
    extras=rows[-170:]
    public=seen.copy()
    for _,p,x,h in extras:
        assert public[p,x][0]==h
        public[p,x]=(h,False,None)
    free,pool=[oracle.menus(a,b,public,e) for e in (False,True)]
    for d in (free,pool):
        for p in t: d.setdefault(p,[b''])
    assert all(set(free[p])<=set(ws) for p,ws in pool.items())
    assert len(pool)==195 and sum(map(len,pool.values()))<=600 and max(map(len,pool.values()))<=16
    assert sum(sum(map(len,ws)) for ws in pool.values())<=24*1024**2
    unknown={(p,hashlib.sha256(w).hexdigest()):(p,1<<i) for p,ws in pool.items() for i,w in enumerate(ws) if w not in free[p]}
    order=[unknown[p,h] for _,p,x,h in extras]
    assert len(unknown)==len(set(order))==170
    assert len(set(h for p,h in unknown))==170
    outcomes={k:not seen[p,x][1] for k,(_,p,x,h) in zip(order,extras)}
    work=Counter()
    costs={p:[oracle.distances(oracle.rows(w),oracle.rows(t.get(p,b'')),work) for w in words] for p,words in pool.items()}
    dom,boxes=oracle.boxes(a,b,pool,work)
    print('preparation',work,flush=True)
    def validate(d):
        worst={p:max((costs[p][x.bit_length()-1],x.bit_length()-1) for x in bits(m))[1] for p,m in d.items()}
        tree={p:pool[p][k] for p,k in worst.items() if pool[p][k]}
        assert check(tree) and price(d,costs)==sum(costs[p][j] for p,j in worst.items())<=D
        assert size(d)>=V and valid(d,boxes)
    return dom,boxes,costs,order,validate,outcomes.__getitem__
