from relays import Relays as Evidence, reduction
from itertools import combinations,product
from progress import _bits
cases=checks=prices=0
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    for mask in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if mask>>t&1:d[j]|=d[i]
        ideals=[x for x in range(1<<n) if all(not d[j]&~x for j in _bits(x))]
        for teams in product(range(n),repeat=n):
            if tuple(dict.fromkeys(teams))!=tuple(range(max(teams)+1)):continue
            cases+=1
            h=Evidence(d,teams,range(n))
            for obj in (h,):
                for x in ideals:
                    for j,r in enumerate(teams):
                        if x>>j&1:continue
                        own=x&h.teams[r]
                        fresh=[]
                        choices=[]
                        for a,u in h.teams.items():
                            if r==a:continue
                            fresh.append(obj.message(r,a,x&u))
                            choices.append({obj.message(r,a,y&u) for y in ideals if not y&u&~x})
                        legal=(x|1<<j) in ideals
                        assert obj.permits(j,own,fresh)==legal
                        for msgs in product(*choices):
                            assert not obj.permits(j,own,msgs) or legal
                            checks+=1
print(cases,checks)
from operator import or_
from functools import reduce
for n in range(1,4):
    f=(1<<n)-1
    for subset in range(1<<f):
        sets=[i+1 for i in _bits(subset)]
        if reduce(or_,sets,0)!=f:continue
        k=min(l for l in range(1,len(sets)+1) if any(reduce(or_,v)==f for v in combinations(sets,l)))
        for m in (1,3):
            d,owners,trace=reduction(n,sets,m)
            z=Evidence(d,owners,trace)
            fixed=n+2*sum(s.bit_count() for s in sets)
            assert sum(s.bit_count() for s in z.schedule.values())==fixed+m*(k+1)
            assert sum(s.bit_count() for s in z.monotone().values())==fixed+m*(n+1)
            prices+=1
print(prices)
