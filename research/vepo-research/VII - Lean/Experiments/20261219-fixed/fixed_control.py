"""Exact bit-mask provider for the crossing schedule and its tight boundary."""
from itertools import combinations, product
from math import comb

if not __debug__:
    raise SystemExit("run with assertions")


def valid(g, d, n, support):
    assert len(support)==g*d and all(0<=x<1<<n for x in support)
    rows = [sum(1<<p for p,s in enumerate(support) if s>>r & 1) for r in range(n)]
    live = (1<<(g*d))-1
    lost = [0]+[(((1<<d)-1)^(1<<x)) << (i*d) for i in range(g) for x in range(d)]
    transcripts = set()
    for f in lost:
        answer = tuple(None if row & f else row for row in rows)
        got = 0
        for x in answer:
            if x is not None:
                got |= x
        if got!=live^f or answer in transcripts:
            return False
        transcripts.add(answer)
    return True


worlds = 0
for d in range(2,9):
    for q in range(d):
        tags = [sum(1<<(d+r) for r in s) for s in combinations(range(q),q//2)]
        g = len(tags)
        assert g==comb(q,q//2)
        masks = [t|(1<<x) for t in tags for x in range(d)]
        assert valid(g,d,d+q,masks)
        worlds += 1+g*d
print("35 middle layers, worlds",worlds)

# Exact Fin 3 × Fin 2 proof witness and all assignments of six weight-two supports.
witness = (3,12,5,10,9,6)
assert valid(3,2,4,witness)
assert not valid(3,2,4,(3,3,5,10,9,6))
ok = duplicates = 0
for tags in product(witness,repeat=6):
    unique = len(set(tags))
    assert valid(3,2,4,tags)==(unique==6)
    ok += unique==6
    duplicates += unique==5
print("4 calls on 3 pairs, successful",ok,"of",6**6,"single duplicate rejected",duplicates)
assert (ok,duplicates)==(720,10800)
assert comb(124,62)<2**121<=comb(125,62)
print("fixed frontier",comb(124,62),2**121,comb(125,62))
