from functools import cache
from itertools import combinations
used=0
def charge(q=1):
    global used
    assert used+q<=850000
    used+=q
for n in (3,4,5):
    bits=[1<<i for i in range(n)]
    full=(1<<n)-1
    edges=[sum(p) for p in combinations(bits,2)]
    @cache
    def dp(u,x):
        if u.bit_count()==1:
            lower=1<<(x|u) if x.bit_count()==1 else 0
            upper=1<<(full^x) if x.bit_count()==3 else 0
            return {(lower,upper)}
        opts=set()
        for v in bits:
            if v&u:
                a=dp(u^v,x)
                b=dp(u^v,x|v)
                charge(len(a)*len(b))
                opts.update((g|h,y|z) for g,y in a for h,z in b)
        return opts
    opts=dp(full,0)
    L={x for x,y in opts}
    U={y for x,y in opts}
    print(n,len(L),len(U),len(opts))
    if n<5:assert len(L)*len(U)==len(opts)
    else:
        assert L==U and len(L)==125
        def leaves(t):
            return {v for v in bits if sum(e&v!=0 for e in edges if t>>e&1)==1}
        lookup={t:leaves(t) for t in L}
        charge(len(L)**2)
        assert opts=={(x,y) for x in L for y in U if lookup[x]&lookup[y]}
        def path(s):
            return sum(1<<(a|b) for a,b in zip(s,s[1:]))
        a=path((1,4,16,8,2))
        b=path((4,1,16,2,8))
        assert (a,b) not in opts
        print("resolved on paths",max((a&x).bit_count()+(b&y).bit_count() for x,y in opts))
for n in range(3,9):
    bits=[1<<i for i in range(n)]
    full=(1<<n)-1
    def mst(u,v):
        seen=u&-u
        total=0
        while seen!=u:
            charge(seen.bit_count()*(u^seen).bit_count())
            val,b=min((w[v|a|b],b) for a in bits if a&seen for b in bits if b&(u^seen))
            total+=val
            seen|=b
        return total
    for seed in range(5):
        w=[(seed*x*x+(seed+1)*x+4)%17 for x in range(1<<n)]
        @cache
        def cost(u,x):
            if u.bit_count()==1:return (w[x]+w[x|u]) if x.bit_count()==2 else 0
            charge(u.bit_count())
            return min(cost(u^b,x)+cost(u^b,x|b) for b in bits if b&u)
        @cache
        def excess(u):
            if u.bit_count()==1:return 0
            charge(u.bit_count())
            return min(excess(u^v)-max(w[v|b] for b in bits if (u^v)&b)+mst(u^v,v)
                       for v in bits if v&u)
        assert cost(full,0)==excess(full)+sum(w[a|b] for a,b in combinations(bits,2))
    print("optimization",n,used)
print("units",used)
