from itertools import combinations,product
from math import comb
from random import Random
from interleaving import Chains,TwoChains
rng=Random(283)
configs=[(a,b,w) for a,b in [(1,1),(1,4),(2,3),(3,2),(3,4),(4,4)]
         for w in range(2,a+b+1)]
def reserve(a,b,w):
    paths=sum(comb(i+j,i) for i in range(a+1) for j in range(b+1))
    edges=1+2*(2*a*b+4+(a-1)*(b+1)+(b-1)*(a+1)+2*(a+b+1)+a+b+a*(b+1)+b*(a+1))
    return comb(a+b,a)+24*(paths+edges+comb(a+b,a)+(a+1)*(b+1))
bound=sum(reserve(*cfg) for cfg in configs)
print('reserve',bound,flush=True)
assert bound<=750000
tot=ok=bad=0
def tick(n):
    global tot
    assert tot+n<=bound
    tot+=n
def probe(z,p):
    chosen={x for c,n in zip(chains,p) for x in c[:n]}
    return [(u,v) for i,u in enumerate(z) if u not in chosen for v in z[i+1:i+1+w] if v in chosen] or [None]
def analyze(m,rows):
    try:return m.analyze(rows)
    except ValueError as e:
        assert '60000' not in str(e)
        return None
for a,b,w in configs:
    chains=(tuple("abcd"[:a]),tuple("xyzt"[:b]))
    m=Chains(chains,w)
    s=TwoChains(chains,w)
    words={}
    pts=list(product(range(a+1),range(b+1)))
    for A in combinations(range(a+b),a):
        tick(1)
        u=[iter(c) for c in chains]
        z=tuple(next(u[int(i not in A)]) for i in range(a+b))
        if any(len({x in chains[0] for x in z[i:i+w]})==1 for i in range(a+b-w+1)):continue
        words[z]={p:probe(z,p) for p in pts}
    if not words:
        assert analyze(m,()) is analyze(s,()) is None
        continue
    for j in range(24):
        z=rng.choice(list(words))
        Q=rng.sample(pts,j%(len(pts)+1))
        tick(len(Q))
        rows=tuple((p,rng.choice(words[rng.choice(list(words)) if j%3==0 else z][p])) for p in Q)
        tick(len(words))
        valid=[G for G in words.values() if all(v in G[p] for p,v in rows)]
        result=analyze(s,rows)
        original=analyze(m,rows)
        if not valid:
            bad+=1
            assert result is None and original is None
            continue
        ok+=1
        tick(result.edges+original.transitions)
        assert original.words==len(valid)
        possible={p for G in valid for p in pts[1:-1] if G[p]==[None]}
        assert possible==set(result.possible)==set(original.support)
        assert result.missing==original.missing
print('matched',ok,bad,tot)
