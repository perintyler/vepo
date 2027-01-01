from menus import *
from pathlib import Path
import sys,ast
base=Path(__file__).resolve().parent.parent
sys.path.extend([str(base/'direct54'),str(base/'obligations11')])
import oracle
from source import direct
a,b,t=oracle.snapshots(sys.argv[1])
check=direct(a,b)
seen=oracle.audit()
oracle.primary={(p,x) for n,p,x,h in oracle.load('native50/keys.json') if n=='021'}
joint=[ast.literal_eval(x[5:]) for x in (base/'freeze53/initial.txt').read_text().splitlines() if x.startswith('near ')]
for ext in (False,True):
    pool=oracle.menus(a,b,seen,ext)
    for p in t: pool.setdefault(p,[b''])
    assert len(pool)==195 and max(map(len,pool.values()))<=14 and sum(map(len,pool.values()))<=600
    assert sum(sum(map(len,ws)) for ws in pool.values())<=24*1024**2
    work=Counter()
    costs={p:[oracle.distances(oracle.rows(w),oracle.rows(t.get(p,b'')),work) for w in words] for p,words in pool.items()}
    dom,boxes=oracle.boxes(a,b,pool,work)
    print(ext,work,flush=True)
    meter=Counter()
    try:
        F=volume(dom,boxes,costs,meter)
    finally: print('meter',meter,flush=True)
    print('frontier',[(i,z) for i,z,d in F],flush=True)
    for c,n,d in F:
        assert c==price(d,costs) and n==size(d) and valid(d,boxes)
    assert F[0][0]==12243
    greedy=grow(F[0][2],boxes,dom,costs,[12243+i for i in range(33)])
    for i,count in joint[ext]:
        c,z,d=max(row for row in F if row[0]<=12243+i)
        assert greedy[i]<=z<=count
        print(i,c,z,greedy[i],count,sum(v.bit_count()>1 for v in d.values()))
    for i in [0,11,32,10**9]:
        c,z,d=max(row for row in F if row[0]<=12243+i)
        worst={p:max((costs[p][x.bit_length()-1],x.bit_length()-1) for x in bits(m))[1] for p,m in d.items()}
        tree={p:pool[p][k] for p,k in worst.items() if pool[p][k]}
        assert check(tree)
        assert sum(costs[p][j] for p,j in worst.items())==c
        print('menu',i,z,[(p,m) for p,m in d.items() if dom[p]>1])
