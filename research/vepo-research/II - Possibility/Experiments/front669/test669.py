from front669 import *
from random import Random
from itertools import product
from audit668 import read
def tiny():
    rng=Random(669)
    V=set(range(1,7))
    universe=[frozenset(i for i,b in enumerate(bits,1) if b) for bits in product([0,1],repeat=6)]
    def term():return rng.choice([*range(1,7),*range(-6,0),TRUE,-TRUE])
    totals=Counter()
    for _ in range(320):
        x={i:bool(rng.randrange(2)) for i in V}
        B={tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),2)) for _ in range(5)}
        K=[(rng.randrange(4),j,term(),term(),rng.randrange(1,40)) for j in range(12)]
        feasible=defaultdict(set)
        for s in universe:
            if valid(toggle(x,s),B):feasible[price(V,K,x,s)].add(s)
        expected={c:z for c,z in feasible.items() if not any(c!=d and all(i<=j for i,j in zip(d,c)) for d in feasible)}
        points=solve3(V,flips(B,set(),{},x),K,x,Work())
        assert points.keys()==expected.keys()
        for c,node in points.items():
            assert len(expected[c])==node[1] and expected[c]=={select(node,k)&V for k in range(node[1])}
        totals[len(points)]+=1
    print('tiny',dict(totals))
    assert support((1,1,1),[(1,1,1),(2,0,1),(0,2,1)],Work())
    assert not support((2,2,1),[(0,3,1),(3,0,1),(2,2,1)],Work())
    w=Work()
    G=frozenset(frozenset([j,j+1]) for j in range(1,241,2))
    points=front(G,{i:basis[2] for i in range(1,241)},w)
    assert set(points)=={(0,0,120)} and points[(0,0,120)][1]==2**120
    print("control",dict(w))

def audit():
    points=defaultdict(dict)
    stats=Counter()
    for line in Path(__file__).with_name("front.log").read_text().splitlines():
        if not line.startswith('point '):continue
        p,j,c,n,lex,s,z=json.loads(line[6:])
        points[tuple(p),j][tuple(c)]=n
        stats["answers"]+=n
        stats["points"]+=1
        stats["lex"]+=lex
        if s is None:
            assert tuple(p)==(16,0) and j==5
            assert all(a<=3*b for a,b in zip((33,6108,48),c)) and tuple(c)!=(11,2036,16)
            stats["unsupported"]+=1
    for p,j,mode,m,c,n,z in read():
        menu=points[p,j]
        assert min(menu,key=lambda e:(e[mode],e[1-mode],e[2]))==tuple(c) and menu[tuple(c)]==n
    P=points[(16,0),5]
    assert (11,2188,14) in P and (11,1960,17) in P
    for k in [11,12]:
        c=min((c for c in P if c[0]<=k and c[2]<=16),key=lambda e:e[1])
        print('budget',k,c)
    print("controls",dict(stats),Counter(len(v) for v in points.values()))
if __name__=='__main__':
    tiny()
    audit()
