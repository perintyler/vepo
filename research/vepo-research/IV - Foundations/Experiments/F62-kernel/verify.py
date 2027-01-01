from itertools import product
from collections import Counter
from random import Random
from frontier import _ANY,_histories,Trace
from learned import Learned,LearnedSupport

rng = Random(62)
stats = Counter()
def verify(sites,L):
    p = Learned(sites,L,10,cuts=range(1,len(sites)),rank_limit=16,basis_limit=128)
    raw = [b"".join(w) for w in product(*sites) if sum(map(len,w))==L]
    truth = sorted(set(raw))
    assert p.distinct==len(truth)
    if not raw:
        assert not list(p.waves(None,None))
        stats['empty'] += 1
        return
    stats['paths'] += p.paths
    stats['distinct'] += p.distinct
    stats['rounds'] += p.support.rounds
    stats['queries'] += p.support.queries
    stats['nontrivial'] += p.support.rounds>1
    for m in [[_ANY]*L,[rng.choice([0,1,2,3]) for _ in range(L)]]:
        expected = [t for t in truth if all(mask>>b&1 for mask,b in zip(m,t))]
        q = p.support.restrict(m)
        assert [q.select(i) for i in range(q.count)]==expected
    def observe(probes):
        for probe in probes:
            assert b"".join(menu[j] for menu,j in zip(sites,probe.choices))==probe.text
            # Reveal the bytes via successive binary questions, including repeats.
            yield Trace(tuple((i,1<<b,v==b) for i,v in enumerate(probe.text)
                              for b in sorted(set(b"".join(truth)))),probe.text)
    got = [r.trace.label for wave in p.waves(observe,rng.randrange) for r in wave]
    assert sorted(got)==truth
    return p

catalog = [(b"",b"\0"),(b"\1",b"\0\1"),(b"\1",b"\1"),(b"\0",b"\1"),
           (b"",b"\1",b"\0"),(b"\1\0",b"\0",b"\1")]
for _ in range(60):
    verify([rng.choice(catalog) for _ in range(rng.randrange(5))],rng.randrange(5))
print('random',stats,flush=True)
sites = []
for prime in (2,3):
    sites.extend([tuple(b"a"*i for i in range(prime))]*2+[(b"b",)])
sites.append(tuple(b"c"*i for i in range(4)))
p = verify(sites,5)
print('variable',p.paths,p.distinct,p.support.rounds,p.support.queries,p.support.widths,p.support.ranks)
assert {p.multiplicity(t) for t in (b"bbccc",b"abbcc",b"baabc",b"abaab")}=={1,2,3,6}
primes = (2,3,5,7,11,13,17,19,23,29,31,37)
g = _histories([[b"0"]+[b"1"]*i for i in primes],len(primes))
a = LearnedSupport(g,12,1,8)
q = a.restrict([_ANY]*12)
assert q.count==4096 and q.select(4095)==b"1"*12
print('product',q.count,a.rounds,a.queries,a.widths,a.ranks)
for g,L in [(_histories([],0),0),(_histories([],1),1)]:
    assert LearnedSupport(g,L,1,1).restrict([_ANY]*L).count==1-L
print('boundary ok')
