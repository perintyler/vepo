from fractions import Fraction as Q
from itertools import combinations, product
from math import prod, log, exp

units=0
def charge(c):
    global units
    assert units+c<=1800000
    units+=c

def masks(n,k):
    return [sum(1<<i for i in u) for u in combinations(range(n),k)]
def free(x):
    a,b=x&7,x>>3
    return a.bit_count()<=1 and b.bit_count()<=1 and not (a.bit_length()&b.bit_length()).bit_count()%2 if b<8 else a.bit_count()<=1 and b.bit_count()<=1

charge(4096)
ok=[free(x) for x in range(4096)]
for k in (1,2):
    grid=[(h,d) for h in range(1,4) for d in (Q(1,2),Q(1,8),Q(0))]
    vals={}
    for h,d in grid:
        left=(d or Q(1,8))/(10000*k*12*k)
        odds=[left/(1-left)]*3+[Q(1,48*k)*(1-d*((h&j).bit_count()%2) if j<=3 else 1) for j in range(1,10)]
        # Integer masses, common denominator
        den=prod(x.numerator+x.denominator for x in odds)
        charge(4096)
        vals[h,d]=[prod(x.numerator if mask>>i&1 else x.denominator for i,x in enumerate(odds)) for mask in range(4096)]
        assert sum(vals[h,d])==den
    tab={}
    for l in range(k+1):
        for u in masks(12,l):
            charge(4096)
            minus=[x for x in range(4096) if ok[x&~u]]
            plus=[x for x in minus if ok[x|u]]
            for g,v in vals.items():
                tab[g,u]=(Q(sum(v[x] for x in minus),sum(v)), Q(sum(v[x] for x in plus),sum(v)))
    def risk(secret,d,u):
        pair=[tab[(h,d),(u>>(12*i))&4095] for i,h in enumerate(secret)]
        return prod(x for x,y in pair)-prod(y for x,y in pair)
    for d in (Q(1,2),Q(1,8),Q(0)):
        gaps=[]
        for secret in product(range(1,4),repeat=k):
            opt=sum(1<<(12*i+h-1) for i,h in enumerate(secret))
            r=risk(secret,d,opt)
            for u in masks(k*12,k):
                charge(1)
                t=sum(((u>>(12*i))&4095)!=1<<(h-1) for i,h in enumerate(secret))
                gap=risk(secret,d,u)-r
                assert gap>=t*d/(600*k)
                if t: gaps.append(gap*k/t)
        print(k,d,len(gaps),"min gap per error times k",float(min(gaps)))
        if not d: assert min(gaps)==0
for ratio in range(12,5001):
    charge(1)
    m=(1<<((ratio//4+1).bit_length()-1))-1
    assert m>=3 and 3*m<=ratio-m and ratio+1-m<=9*m
    assert log(m)>=.3*log(ratio+1)
print("units",units)

