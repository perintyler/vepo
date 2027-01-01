"""Split whole source labels and verify positional recovery."""
from collections import Counter
from itertools import product


def run(where,build=False):
    n=0
    for d in range(2,6):
        w=list(range(d))+[0,1,0]
        for f in product(range(3),repeat=d):
            g=list(f)
            back={x:x for x in g}
            while len(set(g))<d:
                c=Counter(g)
                j=next(i for i,x in enumerate(g) if c[x]>1)
                y=max(g)+1
                back[y]=g[j]
                g[j]=y
                assert len(set(g))==len(c)+1
                assert [back[g[x]] for x in w]==[f[x] for x in w]
                n+=1
    assert not any([f[x] for x in [0,0,1,2]]==[2,0,0,1] for f in product(range(3),repeat=3))
    print(n,"exact factorizations, splitting just one repeated occurrence can fail")
