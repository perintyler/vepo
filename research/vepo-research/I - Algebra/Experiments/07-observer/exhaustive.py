from colors import observe,product,combinations
from collections import Counter
def color(x):
    return x[2] if x else None
pairs=Counter()
for visible in [(3,),(2,3)]:
    words=[w for n in range(2,5) for w in product(visible,repeat=n)]
    graphs=[]
    for u,v,w in product(range(2),repeat=3):
        g={1:(),2:(1,)*u,3:(1,)*v+(2,)*w}
        for cols in product(range(2),repeat=3):
            c=dict(zip(g,cols))
            sig=tuple(observe(g,c,q) for q in words)
            graphs.append((g,c,sig))
    for (g,c,a),(h,d,b) in combinations(graphs,2):
        if a!=b:
            pairs['direct' if any(color(i)!=color(j) for i,j in zip(a,b)) else 'latent']+=1
            continue
        pairs['equal bounded']+=1
        for edges in product([0,1],repeat=len(visible)):
            pred=tuple(t for t,on in zip(visible,edges) if on)
            for col in [0,1]:
                for q in [(0,t) for t in (*visible,0)]+[(0,0,visible[-1])]:
                    x=observe(g|{0:pred},c|{0:col},q)
                    y=observe(h|{0:pred},d|{0:col},q)
                    assert color(x)==color(y)
                    pairs['continuations']+=1
print(pairs)
