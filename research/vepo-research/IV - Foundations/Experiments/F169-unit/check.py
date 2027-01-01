from itertools import product
from fractions import Fraction as F
from functools import cache
units=0
def tick(n=1):
    global units
    units+=n
    assert units<490000
@cache
def options(b):
    # all possible expected (price, availability) pairs for XOR with output masks
    if b==1:
        return {(F(3)+F(3*k,4),F(k,4)) for k in range(5)}
    result=set()
    for (cl,l),(cr,r) in product(options(b//2),options(b-b//2)):
        tick(5)
        a=(2-l)*(2-r)
        for k in range(5):
            chance=l*r*k/4
            cost=cl+cr+a+k*(1-a/4)
            assert cost>=7*b-4+3*b*chance
            result.add((cost,chance))
    return result
for b in (1,2,3,4):
    vals=options(b)
    assert min(c for c,p in vals)==7*b-4
    assert min(c for c,p in vals if p==1)==10*b-4
    print('tree',b,len(vals))
@cache
def local(mask,yd,zd):
    # masks on the selected x. P,Q answers optimized for the actual domains.
    best=0
    for p,q in product(range(16),repeat=2):
        rows=set()
        for y,z,f in product(yd,zd,(0,1)):
            tick()
            if (mask>>y)&1 and f!=y:continue
            i=2*y+z
            rows.add((p>>i&1,q>>i&1,z,f))
        def cnt(i,j):
            return len({(v[i],v[j]) for v in rows})
        val=2*cnt(0,1)+sum(cnt(i,2)+2*cnt(i,3) for i in (0,1))
        best=max(best,val)
    return best
def play(a,b,sy,sz):
    yp=[(0,),(1,)] if sy else [(0,1)]
    zp=[(0,),(1,)] if sz else [(0,1)]
    totals=[]
    for m,yd,zd in product((a,b),yp,zp):
        tick()
        cost=a.bit_count()+b.bit_count()+sum(1 for y in yd if not (m>>y)&1)
        cost+=2*len(yd)*len(zd)+local(m,yd,zd)
        totals.append(cost)
    return F(sum(totals),len(totals))
for sy,sz in product(range(2),repeat=2):
    options_all={(a,b):play(a,b,sy,sz) for a,b in product(range(4),repeat=2)}
    best=min(options_all.values())
    fixed=min(options_all[k,k] for k in (0,3))
    premium=18*(sy+sz)
    assert best+premium>=41 and fixed+premium>=42
    print('ready',sy,sz,'core',best,fixed,'premium',premium)
print('vertices',2*(4*6-1)+1+3+8,'prices',2*(7*6-4)+1+41,2*(7*6-4)+1+42,'units',units)
