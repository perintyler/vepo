from itertools import permutations,product,combinations
from returning import Pricing,separated
from delayed import Evidence,hit
cases=links=loose=paid=patterns=tests=0
def run(d,teams):
    global cases,links,loose,paid,patterns,tests
    n=len(d)
    union=set()
    for t in permutations(range(n)):
        x=0
        for i in t:
            x|=1<<i
            if d[i]&~x:break
        else:
            cases+=1
            assert cases<=10000
            p=Pricing(d,teams,t)
            union.update(p.observed)
            assert p.observed<=p.possible.keys()
            z=Evidence(d,teams,t)
            lo,hi=p.bounds()
            actual=sum(v.bit_count() for v in z.schedule.values())
            assert lo<=actual<=hi
            loose+=lo<actual
            paid+=actual<hi
            tests+=sum(len(v) for v in p.base.tests.values())
            for (a,r),lower in p.lower.items():
                links+=1
                rows=[e for e in z.rows[r] if not e&~z.teams[a]]
                assert hit(rows)[0].bit_count()==len(lower)
    assert union==p.possible.keys()
    patterns+=len(union)
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    for mask in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if mask>>t&1:d[j]|=d[i]
        for teams in product(range(n),repeat=n):
            if tuple(dict.fromkeys(teams))==tuple(range(max(teams)+1)):run(d,teams)
print(cases,links,loose,paid,patterns,tests)
d,a=separated()
for a[4] in (1,2):run(d,a)
print(cases,links,loose,paid,patterns,tests)
