from pairwatch import policy
from itertools import product
from progress import _bits
count=words=negative=0
for n in range(1,7):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        p=policy(d)
        count+=1
        paths=set()
        def visit(pref,rem):
            global words
            if not rem:
                words+=1
                assert words<1000000
                cmp=0
                for i,x in enumerate(pref):
                    for y in pref[:i]:
                        if not d[x]>>y&1:
                            cmp|=1<<(x*n+y)
                paths.add(cmp)
                rank={x:i for i,x in enumerate(pref)}
                got=sum(rank[w]>rank[b if w==a else a] for (a,b),w in p.fixed.items())
                assert 2*got-len(p.fixed)==p.twice_saving(pref)>=len(p.cycles)
            for i in _bits(rem):
                if d[i]&rem==1<<i:visit(pref+[i],rem^(1<<i))
        visit([], (1<<n)-1)
        mask=0
        for x in paths:mask|=x
        assert mask.bit_count()==2*p.pairs
        matched=any(mask^x in paths for x in paths)
        assert matched==bool(not p.cycles)
        negative+=not matched
    print(n,count,words,negative)
