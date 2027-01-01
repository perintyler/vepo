from itertools import combinations,product
from math import comb
def cases(n,b):return sum(comb(comb(n,2),i) for i in range(1,b+1))
small=sum(cases(n,2)*(n*2+8)+cases(n,1)*(n+8)+
          2*(cases(n,2)+cases(n,1))*(16+2*(cases(n,2)+cases(n,1)))
          for n in range(2,7))
large=sum((1<<min(n,2*a))*(2*n*b+4) for n in range(2,12) for a,b in product(range(1,4),repeat=2))
units=small+large+10000
assert units<=750000,units
def masks(n,queries):
    groups={}
    for i in range(n):
        sig=tuple(x<=i<y for x,y in queries)
        groups[sig]=groups.get(sig,0)|(1<<i)
    return tuple(sorted(groups.values()))
def strategies(n,b):
    options=set()
    for size in range(1,b+1):
        for Q in combinations(list(combinations(range(n),2)),size):
            options.add(masks(n,Q))
    return options
def formula(n,a,b,h):
    k=min(n,2*a)
    q,t=divmod(n,k)
    return q+bool(t)<=2*b and min(h,k)*(q-1)+min(h,t)<=2*b
def brute(n):
    second={}
    first={}
    for b in (1,2):
        rows=first[b]=strategies(n,b)
        table=second[b]=[]
        for S in rows:
            conflict=0
            for y in S:
                for i,j in combinations([i for i in range(n) if y>>i&1],2):
                    conflict|=1<<(n*i+j)
            table.append(conflict)
    for a,b in product((1,2),repeat=2):
        limit=0
        for groups in first[a]:
            conflicts=[]
            for g in groups:
                conflicts.append(sum(1<<(i*n+j) for i,j in combinations(range(n),2)
                                     if (g>>i&1) and (g>>j&1)))
            # Which individual classes does each second panel resolve?
            good=[sum((not x&y)<<i for i,x in enumerate(conflicts)) for y in second[b]]
            accepts=0
            for y in good:accepts|=1<<y
            k=len(groups)
            for i in range(k):
                for f in range(1<<k):
                    if accepts>>f&1:accepts|=1<<(f&~(1<<i))
            fail=min((f.bit_count() for f in range(1<<k) if not accepts>>f&1),default=n+1)
            limit=max(limit,fail-1)
        for h in range(1,n+1):assert (limit>=h)==formula(n,a,b,h)
def opposite(cuts):
    d=len(cuts)//2
    return list(zip(cuts[:d],cuts[d:]))
def check(n,a,b):
    if n<=2*a or n<=2*b:return
    cuts=[i*n//(2*a) for i in range(2*a)]
    q=opposite(cuts)
    groups=masks(n,q)
    assert len(groups)==2*a
    for f in range(1,1<<len(groups)):
        if not formula(n,a,b,f.bit_count()):continue
        selected=[g for i,g in enumerate(groups) if f>>i&1]
        need={i for i in range(1,n) if any((g>>(i-1))&3==3 for g in selected)}
        assert len(need)<=2*b
        for i in range(n):
            if len(need)==2*b:break
            need.add(i)
        final=masks(n,opposite(sorted(need)))
        assert all((u&v).bit_count()<=1 for u in selected for v in final)
for n in range(2,7):brute(n)
for n in range(2,12):
    for a,b in product(range(1,4),repeat=2):check(n,a,b)
print("capacities a=b=3", [max(n for n in range(1,37) if formula(n,3,3,h)) for h in range(1,8)])
print("units",units)
