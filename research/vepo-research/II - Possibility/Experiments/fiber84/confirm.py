from proof import *
from relation import reverse
from itertools import product
import random
def check():
    # Discharge the two dynamically gated roots and verify the remaining groups.
    data=load(Path(sys.argv[1]))
    names,rows=extract(data,10000)
    var=[i for i,x in enumerate(data[1]) if x>1]
    low,high=reverse(rows,Counter())
    special=[names.index(n.encode()) for n in ['qa_queue_strict_partial_accept_and_clean_'+s for s in ['batch','land']]]
    def proj(j,graph):
        V=defaultdict(list)
        for n,parts in rows.items():
            if graph[n]>>j&1:
                for p,v in parts.items():
                    if p not in var:continue
                    by=defaultdict(int)
                    for x,(b,e) in enumerate(v):by[b]|=1<<x
                    if len(by)>1:V[p].extend(by.values())
        return tuple(split(data[1][p],V[p]) for p in var)
    relevant={}
    for n,parts in rows.items():
        if any(len(set(v))>1 for v in parts.values()):relevant[n]=(low[n],high[n])
    group=Counter((sum(n for n,(a,b) in relevant.items() if a>>j&1),sum(n for n,(a,b) in relevant.items() if b>>j&1)) for j in range(len(names)) if j not in special)
    counts=Counter()
    for (a,b),w in group.items():
        x=proj(0,{n:int(bool(a&n)) for n in rows})
        y=proj(0,{n:int(bool(b&n)) for n in rows})
        if finer(x,P):
            assert y==x
            counts[x]+=w
        else:assert y==P or not finer(y,P)
    assert counts==Counter({t:w for t,w in lo.items() if finer(t,P)})
    assert sum(w for t,w in counts.items() if size(t)>size(P))==67
    print('verified groups',len(group),len(counts))
    types=list(categories())
    for c,w in types:
        for j in range(1,9):
            v,m=solve(c,j)
            assert all(0<x and x&d==x and x.bit_count()<=j for d,x in zip(c,m.values()))
            assert all(0<solve(c,q)[0] for q in [1])
            if j==1:assert m[3]==1
    assert solve(types[0][0],1)[0]==45
    assert max(extra3(32,x) for x in bits(127))==2
    for j in range(2,9):
        m=33 if j<6 else 126
        assert m.bit_count()<=j and 32&m and m&~32
        assert max(extra3(m,x) for x in bits(127))==max(extra3(solve(types[0][0],j)[1][3],x) for x in bits(127))
    print('gate control checked')
def tiny():
    rng=random.Random(8401)
    cnt=0
    for _ in range(100):
        cells=[list(product(range(2),range(rng.randint(1,3)))) for j in range(2)]
        # Two protected copies and local probes inside cells. k=1.
        def loss(y,S):return sum(all(x[i]!=y[i] for x in S) for i in range(2))
        def minimum(xs,valid):
            nonlocal cnt
            for j in range(1,len(xs)+1):
                for g in combinations(xs,j):
                    cnt+=1
                    assert cnt<=2000000
                    if valid(g):return j
        local=sum(minimum(xs,lambda g:all(loss(x,g)<=1 for x in xs)) for xs in cells)
        allrows=[(i,x) for i,xs in enumerate(cells) for x in xs]
        globalbest=minimum(allrows,lambda s:all(loss(x,[v for p,v in s if p==i])<=1 for i,x in allrows))
        assert local==globalbest
    print('small',cnt)
tiny()
check()
