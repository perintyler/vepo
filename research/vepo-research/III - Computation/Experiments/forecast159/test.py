from itertools import product
from collections import Counter
from math import comb,log2
from functools import cache
stats=Counter()
def step(key,n=1):
    stats[key]+=n
    assert stats.total()<=5000000
@cache
def free(n,d):
    if d<=0:return 0
    if not n:return d
    step('free')
    return free(n-1,d-1)+max(0,free(n-1,d)-1)
@cache
def fixed(a,b,k):
    if a==0:return k
    if b==0:return max(0,k-a)
    step('fixed')
    return fixed(a,b-1,k)+max(0,fixed(a-1,b,k)-1)
def moments(fixed_k=0,depth=15):
    prev=[0]*(depth+2)
    for d in range(1,depth+1):
        N=(prev[0] or fixed_k) if fixed_k else d+prev[0]
        new=[]
        for j in range(len(prev)-1):
            step('moment')
            new.append(comb(N+1,j+2)-prev[j+1]-(0 if fixed_k else prev[j]))
        assert min(new)>=0
        if N<500:
            v=[fixed(i,d-1,fixed_k) if fixed_k else free(i,d) for i in range(N+1)]
            assert v[N]==0 and min(v[:N])>=1
            for j,V in enumerate(new):
                step('direct',N)
                assert V==sum(comb(i,j)*x for i,x in enumerate(v))
        print('threshold',fixed_k,d-1 if fixed_k else d,N if N<10**55 else ('bits',N.bit_length()),log2(log2(N)) if N>1 else None)
        prev=new
moments()
moments(2)
moments(3)
def allocate(n,d,b=None):
    plan={}
    def visit(prefix):
        step('nodes')
        if b!=None and not prefix.count(0)<=b<=prefix.count(0)+n-len(prefix):return []
        if len(prefix)==n:return [prefix]*(d if b!=None else max(0,d-prefix.count(0)))
        no=visit(prefix+(0,))
        yes=visit(prefix+(1,))
        if yes:plan[prefix]=yes.pop()
        return no+yes
    short=visit(())
    assert len(short)==(free(n,d) if b==None else fixed(n-b,b,d))
    due=Counter(short)
    for v in product((0,1),repeat=n):
        if b!=None and v.count(0)!=b:continue
        step('score',n)
        score=sum(plan.get(v[:j])==v for j in range(n))
        assert score+due[v]==(d if b!=None else max(0,d-v.count(0)))
    return plan
for n in range(1,13):
    for d in range(1,5):
        allocate(n,d)
        for b in range(n+1):allocate(n,d,b)
print(stats,flush=True)

