from functools import cache
from itertools import combinations,product
from math import comb
used=0
def charge(k=1):
    global used
    assert used+k<=845000
    used+=k
for n in range(2,7):
    full=(1<<n)-1
    bits=[1<<i for i in range(n)]
    edges=[i|j for i,j in combinations(bits,2)]
    @cache
    def vectors(u,x):
        if x.bit_count()>1:return {0}
        if u.bit_count()==1:
            return {(1<<x)|(1<<(x|u))} if x.bit_count()==1 else {0}
        opts=set()
        for i in bits:
            if i&u:
                a=vectors(u^i,x)
                b=vectors(u^i,x|i)
                charge(len(a)*len(b))
                opts.update(y|z for y in a for z in b)
        return opts
    opts=vectors(full,0)
    assert len(opts)==n**(n-1)
    for mask in opts:
        charge()
        assert sum(1 for i in bits if not mask>>i&1)==1
        pairs=[e for e in edges if mask>>e&1]
        assert len(pairs)==n-1
        reach=1
        for _ in range(n):
            for e in pairs:
                if reach&e:reach|=e
        assert reach==full
    def score(w):
        tree=0
        reach=1
        while reach!=full:
            cost,e=min((w[e],e) for e in edges if e&reach and e&~reach)
            reach|=e
            tree+=cost
        oracle=sum(w[i] for i in bits)-max(w[i] for i in bits)+tree
        charge(len(opts))
        assert oracle==min(sum(w[y] for y in bits+edges if mask>>y&1) for mask in opts)
    for a,b in product(range(4),repeat=2):
        score([(a*x*x+b*x+1)%11 for x in range(1<<n)])
    # Hidden cheap tree law. Fill a path with weight one and other edges with two.
    path=[bits[i]|bits[i+1] for i in range(n-1)]
    score([int(x.bit_count()==2)*(2-int(x in path)) for x in range(1<<n)])
    print(n,len(opts),used)
print("units",used)
