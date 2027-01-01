from itertools import product,combinations
from fractions import Fraction as F
words=list(product((0,1),repeat=3))
def path(x,i):
    j,k=(i+1)%3,(i+2)%3
    if x[i]:
        return (i,),0
    if x[j]:
        return (i,j,k),2+x[k]
    return (i,j),1
rows=[]
for x in words:
    paths,labels=zip(*(path(x,i) for i in range(3)))
    loads=tuple(sum(i in t for t in paths) for i in range(3))
    assert max(loads)<=2
    rows.append(labels)
    assert all(t in [0,3] for t in labels)==(sum(x)>=2)
    print(x,labels,loads)
assert [sum(r[i] in [0,3] for r in rows) for i in range(3)]==[5]*3
assert 4**2*8>5**3
charge=16**3*8*5
assert charge<200000
best=(F(0),)
for masks in product(range(1,16),repeat=3):
    num=0
    den=1
    for i,m in enumerate(masks):
        den*=sum(m>>r[i]&1 for r in rows)
    for r in rows:
        num+=int(all((m>>t)&1 for m,t in zip(masks,r)))
    best=max(best,(F(8*num*num,den),masks,num,den))
print('best squared ratio',best)
print('charged',charge)
