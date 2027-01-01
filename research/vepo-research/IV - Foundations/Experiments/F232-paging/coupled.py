from itertools import combinations,product
from functools import cache
from exact import faults,formula
ops=0
def step():
    global ops
    assert ops<300000
    ops+=1
def trial(q,d,m):
    L,extra=divmod(m,q*d)
    offset=0
    blocks=[]
    for j in range(d):
        count=max(0,min(q,extra-j*q))
        blocks.append(tuple((offset+i)%q for i in range(q*L+count)))
        offset+=count
    assert sum(map(len,blocks))==m
    freq=sorted((sum(a.count(x) for a in blocks) for x in range(q)),reverse=True)
    assert freq[0]-freq[-1]<=1
    for R in range(d,q):
        best=m
        for g in range(R-d+1):
            for globalset in combinations(range(q),g):
                rest=[tuple(i for i in a if i not in globalset) for a in blocks]
                cost=[[None]+[faults(a,r) for r in range(1,R-g-d+2)] for a in rest]
                for allocation in product(range(1,R-g-d+2),repeat=d):
                    if sum(allocation)!=R-g:continue
                    step()
                    now=g+sum(c[r] for c,r in zip(cost,allocation))
                    best=min(best,now)
        target=m-sum(x-1 for x in freq[:R-d])
        assert best==target,(q,d,m,R,best,target)
for q in range(3,8):
    for d in range(2,q):
        for m in range(q*d,q*d*2+1):trial(q,d,m)
    print(q,ops)
