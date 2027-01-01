"""Check minimum accepting depth by removing distinguished alternatives one step at a time."""
from functools import cache


def depth(n,s):
    # Each nonconstant response partitions the cube. Keep the target's side.
    keep=[frozenset(t for t in range(2**n) if bool(t&g)==bool(s&g))
          for g in range(1,2**n)]
    @cache
    def optimum(alts):
        if not alts:
            return 0
        return 1+min(optimum(alts&k) for k in keep if alts-k)
    return optimum(frozenset(range(2**n))-{s})


def run(where,build=False):
    count=0
    for n in range(5):
        ds=[depth(n,s) for s in range(2**n)]
        assert max(ds)==n
        for s,d in enumerate(ds):
            assert d==s.bit_count()+(s!=2**n-1)
            count+=1
        if n>=2:
            assert ds[0]==1<n
    print(count,"minimum depths including width zero")
