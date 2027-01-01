from delayed import Evidence,Monotone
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
            for obj in (h,Monotone(d,teams,range(n))):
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
            # All possible trace changes per receiver. Distinct label per
            # contiguous trace run and off-trace projection is most informative.
            for r,local in h.teams.items():
                senders=[u for a,u in h.teams.items() if r!=a]
                def possible(change):
                    def label(x,u):
                        a=x&u
                        if a!=u&((1<<a.bit_length())-1):return -a
                        return a&change
                    for j in _bits(local):
                        bad=set()
                        for x in ideals:
                            if x>>j&1 or (x|1<<j) in ideals:continue
                            old=[{label(y,u) for y in ideals if not y&u&~x} for u in senders]
                            for msg in product(*old):bad.add((x&local,msg))
                        for x in ideals:
                            if x>>j&1 or (x|1<<j) not in ideals:continue
                            if (x&local,tuple(label(x,u) for u in senders)) in bad:return False
                    return True
                optimum=min(v.bit_count() for v in range(1<<n) if not v&local and possible(v))
                assert optimum==h.schedule[r].bit_count()
                prices+=1
print(cases,checks,prices)
