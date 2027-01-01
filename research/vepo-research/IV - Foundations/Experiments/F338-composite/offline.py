from itertools import permutations
from functools import cache
from math import comb
used=0
def charge(q=1):
    global used
    assert used+q<=845000
    used+=q
def C(m,k):
    return comb(m,k) if 0<=k<=m else 0
def omission(rule,x):
    if type(rule) is int:return rule
    root,off,on=rule
    return on if x>>root&1 else off
def vector(rule,j):
    return tuple((x>>omission(rule,x))&1 for x in range(16) if x.bit_count()==j)

def alltrees():
    @cache
    def recurse(x,u):
        if u.bit_count()==1:
            return {tuple((1<<x) if x.bit_count()==j else 0 for j in range(4))}
        opts=set()
        for i in range(4):
            b=1<<i
            if u&b:
                for l in recurse(x,u^b):
                    for r in recurse(x|b,u^b):
                        charge()
                        opts.add(tuple(v|w for v,w in zip(l,r)))
        return opts
    # Complement of last-zero assignment marks a downward incidence at the same rank.
    return recurse(0,15)
def add(a,b):
    return tuple(x+y for x,y in zip(a,b))
def cohort(opts,j):
    layers=[x for x in range(16) if x.bit_count() in (j,j+1)]
    each={tuple(1-int((T[x.bit_count()]>>x)&1) for x in layers) for T in opts}
    sums=each
    for _ in range(2):
        charge(len(sums)*len(each))
        sums={add(a,b) for a in sums for b in each}
    out=set()
    for s in sums:
        middle=tuple(v for x,v in zip(layers,s) if x.bit_count()==2)
        outside=[v for x,v in zip(layers,s) if x.bit_count()!=2]
        if sorted(outside)==([0,1,1,1] if j==1 else [2,2,2,3]):out.add(middle)
    print("cohort",j,len(each),len(sums),len(out))
    return out
opts=alltrees()
print("vector profiles",len(opts))
low=cohort(opts,1)
high=cohort(opts,2)
print("matches",sum(tuple(3-x for x in p) in high for p in low))
assert any(tuple(3-x for x in p) in high for p in low)

A=(0,2,1)
B=(1,0,3)
for a in range(8):
    for b in range(8):
        if (a+b)%2:continue
        rules=[i%4 for i in range(a+b)]
        if len(rules)%4:
            j=1 if a>len(rules)-2 else 3
            k=1 if not b else 3
            i1=A[1 if j==1 else 2]
            i2=B[1 if k==1 else 2]
            perm=next(p for p in permutations(range(4)) if (p[i1],p[i2])==(0,1))
            rules[-2:]=[tuple(perm[i] for i in t) for t in (A,B)]
        for group,j in ((rules[:a],1),(rules,2),(rules[a:],3)):
            weights=[sum(row) for row in zip(*(vector(t,j) for t in group))] or [0]
            charge(len(group)*len(weights))
            assert max(weights)-min(weights)<=int(j!=2)
print("bounded checks",used)
for m in range(1,80):
    for r in range(m+4):
        a=[C(m,r-j) for j in range(4)]
        charge()
        if not all((a[j-1]+a[j])*j%4==0 for j in range(1,4)):continue
        for j,k in ((0,1),(3,2)):
            assert (a[j]+a[k])//4>=(a[k]+3)//4
print("units",used)

