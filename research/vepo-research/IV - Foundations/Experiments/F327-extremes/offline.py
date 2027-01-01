from math import comb,prod
from itertools import combinations,permutations,product
used=0
def reserve(n):
    global used
    assert used+n<=1300000
    used+=n
for t in range(2,41,2):
    k=2*t+1
    roots=list(range(k+1,k+t))+[k+t+1]
    v=[prod(w-j for j in roots) for w in range(k-t,2*k+1)]
    a=(2*t+1)*comb(2*t-1,t-1)
    reserve(len(v))
    assert v[0]==-a*v[2*t] and v[2*t]<0 and min(v[:2*t]+v[2*t+1:])>=0

V=range(7)
E=list(combinations(V,4))
idx={e:i for i,e in enumerate(E)}
def shadow(family):
    return len({z for i in family for z in combinations(E[i],3)})
def canon(family):
    deg=[sum(x in E[i] for i in family) for x in V]
    colors=[(deg[x],tuple(sorted(tuple(sorted(deg[z] for z in E[i])) for i in family if x in E[i]))) for x in V]
    blocks=[[x for x in V if colors[x]==color] for color in sorted(set(colors))]
    best=None
    for orders in product(*(permutations(c) for c in blocks)):
        reserve(1)
        label=[0]*7
        for i,x in enumerate(v for c in orders for v in c):label[x]=i
        f=tuple(sorted(idx[tuple(sorted(label[x] for x in E[i]))] for i in family))
        if best is None or f<best:best=f
    return best
families={()}
valid=[]
while families:
    new=set()
    count=0
    for F in sorted(families):
        if len(set(x for i in F for x in E[i]))==7:
            valid.append(F)
            count+=1
        for i in range(35):
            reserve(1)
            if i not in F and shadow(F+(i,))<=20:
                new.add(canon(F+(i,)))
    print("level",len(next(iter(families))),len(families),count,used,flush=True)
    families=new
print("candidates",len(valid),"units",used)
print(valid)

