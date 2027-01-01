from selective import *
from itertools import combinations
rng=Random(11301)
def check(f):
    expected=[None]*(f.n+1)
    for x in range(1<<f.n):
        j=x.bit_count()
        expected[j]=best(expected[j],(f.total-f.concrete(x),1,x))
    for mode in ['dynamic','fixed','fixedlex']:
        assert Solver(f,mode).run()==expected
    assert Core(f,'dynamic').run(2)==expected
    assert Selective(f,'dynamic').run(2)==expected
for n in range(2,10):
    for _ in range(20):
        m=[rng.randrange(1<<n) for i in range(8)]
        g=[]
        for v in m:
            guards=[0]+[i*s for i in labels(v) for s in (-1,1)]
            g.append([(rng.randrange(8),rng.choice(guards)) for j in range(2)])
        check(Family(fixture=(g,m,n)))
n=9
m=[a|b for a,b in combinations(bits((1<<n)-1),2)]
f=Family(fixture=([[] for _ in m],m,n))
check(f)
for mode in ['dynamic','fixed']:
    s=Solver(f,mode)
    s.run()
    print('clique',mode,s.w)
for tag in tags[:-1]:
    for source in ['dynamic','fixed']:
        p=Path(__file__).with_name(tag+source+'.json')
        if p.exists():assert p.read_bytes()==p.with_name(tag+'core.json').read_bytes()
print('ok')
