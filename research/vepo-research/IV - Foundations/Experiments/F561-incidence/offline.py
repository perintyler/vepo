from itertools import product

# bit order A1..4 B1..4, private A2 A3 B2 B3
edges=[(i,j+4) for i in range(4) for j in range(i+1)]
private=102
low,high=17,136
units=3**8*11+2**18*2+2**13
assert units<=750000
def hit(x):
    return any(x>>i&1 and x>>j&1 for i,j in edges)
good=[not hit(x) for x in range(256)]
def responses(f):
    # exact relevance by singleton flips over free completions
    r={}
    for x in range(256):
        if good[x]:
            r.setdefault(x&f,f)
            for k in range(8):
                if not good[x|1<<k]:
                    r[x&f]|=1<<k
    return r
def check(f):
    r=responses(f)
    if f&6:
        reply=(f&15)|(f&128 if not f&8 else 0)
    elif f&96:
        reply=(f&240)|(f&1 if not f&16 else 0)
    else:
        reply=0
    need=r[reply]
    assert need&low and need&high
    p=(need&private).bit_count()
    assert p>=3 and (p==4 or need&low==low or need&high==high)
    # Extra high A3, or low B2. Translate to inner bits.
    if f in (28,56):
        paid=128 if f==28 else 1
        assert all((q&private).bit_count()+bool(q&(129^paid))<=3 for q in r.values())
    return p,need&high==high,need&low==low
local=list(map(check,range(256)))
def worst_lower(n,es):
    # enumerate every first batch, cost of constructed transcript
    hist={}
    for ends in range(4**n):
        opts=[]
        for h,l in es:
            end=((ends>>(2*h)&1)<<3|(ends>>(2*h+1)&1)<<7|
                 (ends>>(2*l)&1)<<4|(ends>>(2*l+1)&1))
            opts.append([(p,(a<<h)|(b<<l)) for i,(p,a,b) in enumerate(local)
                         if i&~private==end])
        for chosen in product(*opts):
            c=n
            mask=0
            for p,v in chosen:
                c+=p
                mask|=v
            c+=mask.bit_count()
            hist[c]=hist.get(c,0)+1
    assert sum(hist.values())==2**(2*n+4*len(es))
    print(es,sorted(hist.items()))
    return min(hist)
assert worst_lower(3,[(0,1),(1,2)])==10
assert worst_lower(3,[(0,1),(1,2),(2,0)])==14
print("units",units)
