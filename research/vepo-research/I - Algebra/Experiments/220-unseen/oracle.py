from itertools import permutations,product,combinations
from returning import Pricing,separated
from delayed import Evidence
from unseen import certify,Delegate
cases=probes=saved=paid=universal=0
def run(d,teams):
    global cases,probes,saved,paid,universal
    n=len(d)
    check=certify(d,teams,range(n))
    for t in permutations(range(n)):
        x=0
        for i in t:
            x|=1<<i
            if d[i]&~x:break
        else:
            cases+=1
            assert cases<=10000
            p=Pricing(d,teams,t)
            lo,hi=p.bounds()
            actual=sum(v.bit_count() for v in Evidence(d,teams,t).schedule.values())
            z=Delegate(d,teams,t)
            cost=x=0
            for v in t:
                for j in range(n):
                    probes+=1
                    assert z.permits(j)==(not (x>>j&1) and not d[j]&~(x|1<<j))
                cost+=len(z.step(v))
                x|=1<<v
            assert lo<=actual<=cost<=hi
            if check is not None:
                assert actual==hi
                universal+=1
            saved+=cost<hi
            paid+=actual<cost
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    for mask in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if mask>>t&1:d[j]|=d[i]
        for teams in product(range(n),repeat=n):
            if tuple(dict.fromkeys(teams))==tuple(range(max(teams)+1)):run(d,teams)
print(cases,probes,saved,paid,universal)
d,a=separated()
for a[4] in (1,2):run(d,a)
run(d+[67],a+[3])
print(cases,probes,saved,paid,universal)
