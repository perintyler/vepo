from payload315 import *
rng=Random(315)
w=Work()
n=0
for j in range(100):
    X=[(v,0)for v in range(7)]
    sizes={e:rng.randrange(20)for e in X}
    G={e:{a for a in X if a<e and rng.randrange(5)==0}for e in X}
    G[X[0]].add(X[1]);G[X[1]].add(X[0])
    opts=companions(sizes,G,X[0],4,w)
    for t in product(range(2),repeat=7):
        if sum(t)not in (3,4)or any(t[i]<t[k]for (i,_),row in G.items()for k,b in row):continue
        n+=1
        assert opts[0][0]<=sum(sizes[i,0]for i in range(7)if t[i]==t[0])
print(n,w)
