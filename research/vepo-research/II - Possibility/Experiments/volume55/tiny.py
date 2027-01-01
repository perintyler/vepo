from menus import *
from itertools import product
import random
rng=random.Random(5501)
w=Counter()
for trial in range(100):
    n=2+trial%3
    costs={p:[rng.randint(-25,25) for _ in range(rng.randrange(1,4))] for p in range(n)}
    dom={p:(1<<len(x))-1 for p,x in costs.items()}
    boxes=[tuple(sorted((p,rng.randint(1,dom[p])) for p in rng.sample(range(n),rng.randrange(1,min(n,3)+1)))) for _ in range(rng.randrange(8))]
    expected=Counter()
    for masks in product(*(range(1,m+1) for m in dom.values())):
        w['submenus']+=1
        assert w['submenus']<=200000
        values=[]
        allowed=True
        for x in product(*([i for i in range(len(costs[p])) if m>>i&1] for p,m in enumerate(masks))):
            w['vectors']+=1
            assert w['vectors']<=2000000
            allowed &= all(any(not (1<<x[p])&s for p,s in b) for b in boxes)
            values.append(sum(costs[i][v] for i,v in enumerate(x)))
        if allowed:
            u=max(values)
            expected[u]=max(expected[u],len(values))
    actual=volume(dom,boxes,costs,w)
    if not expected: assert actual==[]
    else:
        m=min(expected)
        for i in range(m,m+33):
            assert max(n for c,n,_ in actual if c<=i)==max(n for c,n in expected.items() if c<=i)
        assert actual[-1][1]==max(expected.values())
        for c,n,menu in actual:
            assert c==price(menu,costs) and n==size(menu) and valid(menu,boxes)
print(w)
