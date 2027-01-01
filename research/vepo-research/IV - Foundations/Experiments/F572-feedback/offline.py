from itertools import product,combinations
from collections import defaultdict
def price(n,a,b):
    p=((b+1)&-(b+1)).bit_length()-1
    u=((1<<n)-1-a).bit_length()
    return max(a.bit_count(),b.bit_count(),u-p+(a&((1<<p)-1)).bit_count()+(b>>u).bit_count())
def legal(n,q):
    S=[sum(1<<i for i in C) for k in range(q+1) for C in combinations(range(n),k)]
    return [f for f in product(S,repeat=2) if price(n,*f)<=q]
def run(n,f,tape):
    mask=(1<<n)-1
    a,b=f
    A,B=tape
    x=(A&a).bit_length()
    r=B&b
    y=(r&-r).bit_length()-1 if r else n
    if x<=y:
        u=(mask^a)&((1<<y)-1)
        v=(mask^b)&((1<<n)-(1<<x))
        h=max(x,u.bit_length())
        l=min(y,(v&-v).bit_length()-1 if v else n)
        a|=(1<<n)-(1<<l)
        b|=(1<<h)-1
    return a,b,a&A,b&B
def cost(t):return t[0].bit_count()+t[1].bit_count()
units=1024*6*6+sum(sum(__import__('math').comb(3*q-1,j) for j in range(q+1))**2
                        for q in [2,3,4])+100000
assert units<=750000,units

n=5
opts=legal(n,2)
print(len(opts))
for f in opts:
    groups=defaultdict(set)
    larger=[g for g in opts if all((x&y)==x for x,y in zip(f,g))]
    for t in product(range(32),repeat=2):
        groups[run(n,f,t)].add(tuple(cost(run(n,g,t)) for g in larger))
    assert all(len(v)==1 for v in groups.values())
for q in (3,4):
    n=3*q-1
    opts=legal(n,q)
    common=((1<<q)|(1<<(q+1)),1<<(q-1))
    hidden=[((1<<(n-q))|(1<<j),1) for j in (q,q+1)]
    for f in opts:
        if f[0]>> (n-q)==(1<<q)-1:
            assert run(n,f,hidden[0])==run(n,f,hidden[1])
    winners=[]
    for h in hidden:
        costs={f:sum(cost(run(n,f,t)) for t in [common,h]) for f in opts}
        assert min(costs.values())==4*q
        winners.append([f for f,v in costs.items() if v==4*q])
    assert all(len(w)==1 for w in winners) and winners[0]!=winners[1]
    print(n,winners)
print("units",units)
