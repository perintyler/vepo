"""Find a missed incomparable in a shorter list, hit by hit."""
from historybranchhierarchy_hierarchy_control import cases


def candidates(n,d,a):
    return [((1<<n)-1)^s for s in sorted(d)]+[s^1<<j for s in sorted(a) for j in range(n)]


def run(where,build=False):
    count=0
    for d,a in cases(3):
        xs=candidates(3,d,a)
        assert len(xs)==len(d)+3*len(a)
        for s in d:
            holes={t for t in range(8) if s&~t and t&~s}-a
            assert bool(holes)==bool(holes.intersection(xs))
            count+=1
    print(count,"per-hit checks")
