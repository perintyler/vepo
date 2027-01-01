from tree279 import *
from random import Random
rng=Random(279)
w=Work()
for n in range(2,6):
    X=(1<<n)-1
    trees=[]
    for edges in combinations(combinations(range(n),2),n-1):
        G={0}
        for _ in range(n):
            for a,b in edges:
                if a in G or b in G:G.update([a,b])
        if len(G)==n:trees.append(edges)
    for t in range(80):
        sets={a for a in range(1,X)if rng.randrange(5)==0}
        e,T=max_tree(X,sets,w)
        def cost(edges):
            return sum(m.bit_count()-1-sum((m>>a)&(m>>b)&1 for a,b in edges)for m in sets)
        assert cost(T)==e==min(map(cost,trees))
    assert max_tree(X,{X^(1<<a)for a in range(n)},w)[0]==n-2
    assert not max_tree(X,{(1<<i)-1 for i in range(1,n)},w)[0]
    print(n,len(trees),w)
