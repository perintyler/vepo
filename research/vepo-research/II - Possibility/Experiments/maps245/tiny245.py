from maps245 import *
from random import Random
rng=Random(245)
w=Work()
total=nvalid=0
try:make([[0,0],[0,1]],[((0,1),(1,2))])
except AssertionError:pass
else:assert False
for it in range(150):
    k=rng.randint(2,4);n=rng.randint(2,5)
    D=[[rng.randrange(k)for j in range(k)]for i in range(n)]
    C=[[x%3-1 for x in row]for row in D]
    B=[]
    for i,j in combinations(range(n),2):
        for x,y in product(sorted(set(D[i])),sorted(set(D[j]))):
            if not rng.randrange(4):
                B.append(tuple((a,sum(1<<b for b,v in enumerate(D[a])if v==h))for a,h in [(i,x),(j,y)]))
    S,A=make(D,B)
    good={X:sum(c[j]for j,c in zip(X,C))for X in product(*map(indices,S))if not violation(X,B)}
    total+=prod(m.bit_count()for m in S)
    nvalid+=len(good)
    for ac,order in [(True,None),(False,None),(True,list(range(n)))]:
        g=Graph(S,A,ac,order,w)
        if not good:
            assert g.root==-1
            continue
        for h,cost in ((C,min(good.values())),([[0]*k]*n,0)):
            V=g.score(h)
            opt,num=V[g.root]
            assert opt==cost
            assert {g.get(h,V,t)for t in range(num)}=={X for X,z in good.items()if h is not C or z==cost}
            assert num==sum(h is not C or z==cost for z in good.values())
print(total,nvalid,w)
n=11
D=[[0,1]]*(2*n)
B=[((i,1<<a),(i+n,1<<(1-a)))for i in range(n)for a in range(2)]
S,A=make(D,B)
for order in [None,list(range(2*n)),[j for i in range(n)for j in (i,i+n)]]:
    w=Work();g=Graph(S,A,True,order,w)
    assert g.score([[0,0]]*(2*n))[g.root]==(0,1<<n)
    print('matching',w)
