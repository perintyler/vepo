from collections import Counter,defaultdict
from itertools import combinations
from functools import cache
from math import factorial

units=0
def charge(n=1):
    global units
    assert units+n<=750000
    units+=n

@cache
def pair(d,a,b):
    charge()
    if len(a)!=len(b): return {}
    if not a: return {():1}
    ways=Counter()
    for t,num in Counter(b).items():
        charge()
        if a[0]+t>d: continue
        i=b.index(t)
        for rest,c in pair(d,a[1:],b[:i]+b[i+1:]).items():
            charge()
            ways[tuple(sorted(rest+(a[0]+t,)))]+=c*num
    return ways

def solve(d,items):
    charge(len(items)+1)
    buckets=defaultdict(lambda:[[],[]])
    single=0
    for x,m in items:
        if m==0: single+=1
        else:
            j=m.bit_length()-1
            buckets[j,x>>(j+1)][(x>>j)&1].append((x,m^(1<<j)))
    out={(1,)*single:1}
    for l,r in buckets.values():
        if not l or not r: return {}
        left=solve(d,l)
        right=solve(d,r)
        nxt=Counter()
        for a,ca in left.items():
            for b,cb in right.items():
                charge()
                for z,cz in pair(d,a,b).items():
                    for old,v in out.items():
                        charge()
                        nxt[tuple(sorted(old+z))]+=v*ca*cb*cz
        out=nxt
    return out

def count(d,masks):
    return solve(d,list(enumerate(masks))).get((d,)*(len(masks)//d),0)

def partitions(d,sites):
    charge()
    if not sites:
        yield ()
        return
    for others in combinations(sites[1:],d-1):
        rem=tuple(x for x in sites[1:] if x not in others)
        for rest in partitions(d,rem):
            yield ((sites[0],*others),)+rest
def masks(groups):
    out=[0]*sum(map(len,groups))
    for g in groups:
        charge(len(g)**2)
        for x,y in combinations(g,2):
            bit=1<<((x^y).bit_length()-1)
            out[x]|=bit
            out[y]|=bit
    return tuple(out)
for d,n in [(2,8),(3,9),(4,8),(5,10),(6,12)]:
    table=Counter(masks(g) for g in partitions(d,tuple(range(n))))
    assert table.total()==factorial(n)//(factorial(d)**(n//d)*factorial(n//d))
    assert all(count(d,x)==v for x,v in table.items())
    print(d,n,table.total(),len(table),max(table.values()),units)
for v in [(9,5,5,9,4,2,3,3,8,2,3,3),(1,1,1)]:
    assert count(3,v)==0
assert solve(3,[(0,4),(2,5),(3,5),(4,4),(6,5),(7,5)])=={(3,3):1}
assert pair(5,(1,2),(1,2))=={(2,4):1,(3,3):1}
for d in (2,4,8):
    n=64
    m=n//d
    v=(d-1)*m
    obs=(v,)*n
    assert count(d,obs)==factorial(m)**(d-1)
    print('uniform',d,n,count(d,obs))
print('charged incl replay',2*units)
