from overlap476 import *
L=Work()
r=Random(476)
for _ in range(60):
    groups={}
    weights={}
    for i in range(7):
        v=r.randrange(32)
        ss=list(subsets(v))
        groups[i]=v,r.sample(ss,r.randint(1,len(ss)))
        weights[i]=r.randint(1,20)
    z,s=choose(groups,weights,L)
    costs=[]
    for m in range(128):
        inds=[i for i in groups if m>>i&1]
        if all(sum((x&groups[i][0]) in groups[i][1] for i in inds)<=1 for x in range(32)):
            costs.append(sum(weights[i] for i in inds))
    assert max(costs)==z
print(60,dict(L))
