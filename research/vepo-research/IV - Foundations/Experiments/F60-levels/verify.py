from collections import Counter
from itertools import product
from math import comb, factorial
from random import Random
from frontier import _histories, _ANY
from support import Support, TooManyLevels
from segments import Segments

def check(g,L,truth,s):
    try:
        a = Support(g,L,s,16)
    except TooManyLevels as e:
        assert len(e.args[0])>s and set(e.args[0])<=set(truth.values())
        return 'over'
    assert set(a.levels)==set(truth.values())
    for masks in [[_ANY]*L,[rng.choice((0,1,2,3)) for i in range(L)]]:
        allowed = sorted(t for t in truth if all(m>>b&1 for b,m in zip(t,masks)))
        q = a.restrict(masks)
        assert q.count==len(allowed)
        assert [q.select(i) for i in range(q.count)]==allowed
    return 'ok' if truth else 'empty'

rng = Random(60)
stats = Counter()
for _ in range(100):
    sites = [rng.choice([(b"",b"\0"),(b"\1",b"\0\1"),(b"\1",b"\1"),(b"\0",b"\1"),
                          (b"",b"\1"),(b"\1\0",b"\0")]) for j in range(rng.randrange(4))]
    L = rng.randrange(5)
    truth = Counter(w for words in product(*sites) if len(w:=b"".join(words))==L)
    stats[check(_histories(sites,L),L,truth,2)]+=1
print('random',stats,flush=True)
for n in [1,2,8,60]:
    g = _histories([(b"",b"")]*n+[(b"x",b"x",b"y")]+[(b"",b"")]*n,1)
    truth = {b"x":2**(2*n+1),b"y":2**(2*n)}
    assert check(g,1,truth,1)=='over'
    assert check(g,1,truth,2)=='ok'
    print(n,sorted(truth.values()))
g = _histories([(b"aa",b"ba",b"bb")],2)
try: Support(g,2,2,1)
except OverflowError: pass
else: raise AssertionError("rank limit")
for n in (2,3,4,5):
    sites = ([(b"",b"0",b"1")]*(n-1)+[(b"1",)]+[(b"0",b"1")]*(n-1)
             +[(b"#",)]+[(b"",b"a")]*(n-1))
    plan = Segments(sites,2*n,n+1,cuts=(n-1,2*n-1))
    a = Support(plan._graph,2*n,1,100)
    q = a.restrict([_ANY]*(2*n))
    assert q.count==plan.paths
    assert all(plan.multiplicity(q.select(i))==1 for i in (0,q.count//2,q.count-1))
    print('separated',n,q.count,a.widths,flush=True)
for s in range(1,8):
    c = [(-1)**i*comb(2*s,i)*factorial(2*s+1)//(i+1) for i in range(2*s+1)]
    vals = [sum(v*(i+1)**j for i,v in enumerate(c)) for j in range(2*s+2)]
    assert vals[0] and not any(vals[1:-1]) and vals[-1]
print('twins through s=7')
