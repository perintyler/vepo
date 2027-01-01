from random import Random
from itertools import accumulate
from reads import Source
from witness import Probe
from summaries import Index,plan
rng=Random(200)
steps=0
def value(d,k):return (ord(d[0])+int(k[1:-3]))%5==0
def observe(d,n):return {k:value(d,k) for k in n}
def gen():return Probe(Source(rng.choice("ad")*64,"p%d.py"%rng.randrange(91)),bool(rng.getrandbits(1)))
for q,h in [(1,20),(2,4),(2,33),(2,100),(2,256),(3,54),(4,32),(7,15),(16,16)]:
    n=q*h
    p=tuple(gen() for _ in range(n))
    changes=[{i:gen() for i in rng.sample(range(n),n//10+1)} for _ in range(5)]
    for mode in ("interval","rotate"):
        assert steps+3*n*n+6*n*q<2500000
        I=Index(p,q,mode,observe)
        P=I.layout
        steps+=P.memberships
        for edits in changes:
            report=I.replace(edits)
            bits=[int(value(z.source.delta,z.source.path)!=z.expected_fault) for z in I.panel]
            assert list(map(I.prefix,range(n+1)))==list(accumulate(bits,initial=0))
            for wave in report.waves:
                seen=[r for i in wave for r in P.writes[i]]
                assert len(seen)==len(set(seen))
            steps+=n+n*q+report.writes
        print(n,q,mode,P.peak,P.memberships,steps)
print('units',steps)
