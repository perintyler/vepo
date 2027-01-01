from menus import *
from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'direct54'))
import oracle

def grow_group(menu,boxes,costs,budgets,work):
    def high(p,m): return max(costs[p][b.bit_length()-1] for b in bits(m))
    incident=defaultdict(list)
    for box in boxes:
        for p,_ in box: incident[p].append(box)
    result=[]
    for cap in budgets:
        current={p:m&-m for p,m in menu.items()}
        score=price(current,costs)
        while True:
            best=None
            for p,prices in costs.items():
                cur=current[p]
                old=high(p,cur)
                candidates=defaultdict(int)
                for j,c in enumerate(prices):
                    if cur>>j&1 or c-old+score>cap: continue
                    work['tests']+=1
                    assert work['tests']<=6000000
                    current[p]=cur|1<<j
                    if valid(current,incident[p]): candidates[max(c,old)-old]|=1<<j
                current[p]=cur
                m=cur
                for gain in sorted(candidates):
                    m|=candidates[gain]
                    reward=math.log(m.bit_count()/cur.bit_count())
                    rank=(float('inf') if gain==0 else reward/gain,reward,-gain,p,m)
                    if best is None or rank>best: best=rank
            if best is None: break
            _,_,neg,p,m=best
            score-=neg
            current[p]=m
            assert score<=cap and valid(current,boxes)
        assert price(current,costs)==score
        result.append(size(current))
    return result

a,b,t=oracle.snapshots(sys.argv[1])
seen=oracle.audit()
oracle.primary={(p,x) for n,p,x,h in oracle.load('native50/keys.json') if n=='021'}
for ext in (False,True):
    pool=oracle.menus(a,b,seen,ext)
    for p in t: pool.setdefault(p,[b''])
    w=Counter()
    costs={p:[oracle.distances(oracle.rows(wd),oracle.rows(t.get(p,b'')),w) for wd in words] for p,words in pool.items()}
    dom,boxes=oracle.boxes(a,b,pool,w)
    top=volume(dom,boxes,costs,Counter())
    budgets=list(range(12243,12276))
    exact=[max(z for i,z,d in top if i<=c) for c in budgets]
    g=grow_group(top[0][2],boxes,costs,budgets,w)
    assert all(x<=y for x,y in zip(g,exact))
    print(ext,w,'ties',sum(x==y for x,y in zip(g,exact)))
    print([(k,x,y) for k,(x,y) in enumerate(zip(g,exact)) if x<y])
