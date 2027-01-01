from itertools import product
from math import comb
def local(m,b,single_a,single_b,free):
    # Remaining categories A only, B only, A middle and B middle
    size=(single_a,single_b,free,free)
    k=m//3
    extra=int(m%3==2)
    L=2*k+extra
    three=single_a+single_b<=(L+1)*b
    # if switching to two states based on private counts alone, then
    # (single_a+single_b)+free <= mb bounds the residual total
    for subset in range(1,16):
        a,c,x,y=s=[bool(subset>>i&1) for i in range(4)]
        if any(sel and n==0 for sel,n in zip(s,size)): continue
        if not ((a or x) and (c or y)):continue
        if three and x and y:continue
        slots=2*k+k*(x+y)+extra if three else 2*L
        assert sum(w for w,t in zip(size,s) if t)<=(1+slots)*b
    return three
def layouts(U):
    if not U:
        yield ()
        return
    for j in U:
        if j==U[0]: pair=(j,)
        else:pair=(U[0],j)
        for q in layouts(tuple(i for i in U if i not in pair)):
            yield (sum(1<<i for i in pair),)+q
def forced(pages,n,choices=None):
    full=(1<<(2*n))-1
    # adjacent pairs A B in each chain, contiguous 2L bits
    ones=sum(1<<(2*i) for i in range(n))
    def price(p):
        active=full^p
        free=active&((active&ones)<<1 | (active&(full^ones))>>1)
        G=[0]
        for off in range(0,n,n//2):
            chain=((1<<n)-1)<<(2*off)
            G=[prev|mask for prev in G for mask in
               (active&chain&ones,active&chain&~ones,free&chain)]
        return max(sum(bool((p|r)&v) for v in pages) for r in G)
    # test all selections of first pages
    return min(price(sum(z for i,z in enumerate(pages) if j>>i&1))
               for j in (range(1<<len(pages)) if choices is None else choices))
shapes=[(m,b) for m in range(1,9) for b in range(1,5)]
units=40*32*9+15*sum(comb(m*b+3,3) for m,b in shapes)+9*(2**4*105+2**5*420)
assert units<=750000
cases=[0,0]
for m,b in shapes:
    for x in range(m*b+1):
        for y in range(m*b-x+1):
            for z in range(m*b-x-y+1):
                cases[local(m,b,x,y,z)]+=1
print("two/three",cases)
hist={}
for p in layouts(tuple(range(8))):
    if len(p)>5:continue
    q=forced(p,4)
    assert q>=4
    hist[q]=hist.get(q,0)+1
# two length-eight chains. deterministic interleavings and first waves.
for h in range(40):
    row=[((2*h+1)*j+h)%32 for j in range(32)]
    p=[(1<<row[j])|(1<<row[31-j]) for j in range(16)]
    assert forced(p,16,[(h+257*j)%65536 for j in range(32)])>=12
print("lower certificates",sorted(hist.items()),"units",units)
