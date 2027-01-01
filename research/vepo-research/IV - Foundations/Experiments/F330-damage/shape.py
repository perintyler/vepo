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

for n in (5,):
    idx=range(1<<n)
    peak=cases=comp=0
    signs=0
    shapes=set()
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
            yes=[x for x in idx if mask>>x&1 and f[x]]
            cases+=1
            if any(x!=y and x&y==x for x in yes for y in yes):
                comp+=1
                if witness is None:witness=(f,yes,mask)
            if len(yes)==6: shapes.add((sum(f),tuple(sum(f[z] for z in idx if z.bit_count()==i) for i in range(n+1))))
            peak=max(peak,len(yes))
            for j in range(n): signs=max(signs,abs(sum((-1)**((x&~(1<<j)).bit_count()) for x in idx if mask>>x&1)))
    print(sorted(shapes))
    print(n,cases,peak,comb(n-1,n//2),signs,comp,witness)
print("units",used)

