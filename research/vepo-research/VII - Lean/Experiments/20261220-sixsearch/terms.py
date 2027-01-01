from random import Random
from itertools import product
from functools import cache
rng=Random(1307)
def fore(es):
    @cache
    def solve(events):
        if not events:return ((0,1),)
        scores=set()
        for i in range(6):
            b=1<<i
            if not any(m&b for m,v in events):continue
            l,r=[tuple((m&~b,v&~b) for m,v in events if (not (m&b) or v&b==a) and (m&~b).bit_count()>2) for a in (0,b)]
            for (d,k),(e,t) in product(solve(l),solve(r)):
                scores.add((1+max(d,e),k+t))
        return tuple((d,k) for d,k in sorted(scores) if not any(a<=d and b<=k and (a,b)!=(d,k) for a,b in scores))
    return solve(es)
if __name__=='__main__':
    opts=[i for i in range(64) if 3<=i.bit_count()<=5]
    for k in range(30000):
        es=tuple((m,rng.randrange(64)&m) for m in rng.sample(opts,rng.randrange(3,9)))
        f=fore(es)
        if len(f)>1:
            print(k,es,f,flush=True)
            if k>1000:break

