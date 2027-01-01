from functools import cache
from itertools import product
from math import comb
used=0
def reserve(n):
    global used
    assert used+n<=780000
    used+=n
def funcs(n,y=()):
    x=len(y)
    if x==1<<n:
        yield y
        return
    if not any(y[x^(1<<j)] for j in range(n) if x>>j&1):
        yield from funcs(n,y+(0,))
    yield from funcs(n,y+(1,))

from math import factorial
for n in range(2,6):
    idx=range(1<<n)
    peak=cases=comp=0
    signs=0
    norm=factorial(n-1)
    tilted=0
    equality=0
    other=0
    witness=None
    from itertools import permutations
    orbits=set()
    maps=[tuple(sum(((x>>i)&1)<<p[i] for i in range(n)) for x in idx) for p in permutations(range(n))]
    for f in funcs(n):
        reserve(1)
        if f in orbits:continue
        reserve(len(maps))
        orbits.update(tuple(f[i] for i in p) for p in maps)
        @cache
        def dp(u,z):
            if u.bit_count()==1:
                return [((1<<z)|(1<<(z|u))) if f[z]!=f[z|u] else 0]
            opts=set()
            for j in range(n):
                a=1<<j
                if u&a:
                    left=dp(u^a,z)
                    right=dp(u^a,z|a)
                    reserve(len(left)*len(right))
                    opts.update(l|r for l in left for r in right)
                    if 0 in opts:return [0]
            good=[]
            for x in sorted(opts,key=int.bit_count):
                reserve(1)
                if not any(x&y==y for y in good):good.append(x)
            return good
        for mask in dp((1<<n)-1,0):
            if not mask:continue
            no=[x for x in idx if mask>>x&1 and not f[x]]
            cases+=1
            cost=sum(norm//comb(n-1,x.bit_count()) for x in no)
            peak=max(cost,peak)
            symmetric=all(len({f[x] for x in idx if x.bit_count()==r})<=1 for r in range(n+1))
            if symmetric:
                assert cost==norm
                equality+=1
            elif cost>other:
                other=cost
                witness=(f,no,mask)
            if cost>norm:comp+=1
    print(n,cases,norm,peak,equality,other,comp,witness)
print("units",used)

