"""Compute the minimum query depth by finite decision-tree recursion."""
from functools import cache
from historyadd_union_control import families,covers,maxima


def run(where,build=False):
    fam=families()
    all_worlds=(1<<len(fam))-1
    yes=[]
    for target in fam:
        yes.append(sum(1<<i for i,source in enumerate(fam)
                       if all(any(covers(u,v) for u in source) for v in target)))
    # Every test is a subset of the six patterns. A yes reply says all pass.
    replies=[sum(1<<i for i,w in enumerate(fam) if w<=allowed) for allowed in fam]
    # Search depths zero through two over the complete finite reply table.
    checked=0
    for target,good in zip(fam,yes,strict=True):
        @cache
        def possible(worlds,d):
            if not worlds&good or not worlds&~good:
                return True
            if not d:
                return False
            return any(possible(worlds&r,d-1) and possible(worlds&~r,d-1)
                       for r in replies if worlds&r and worlds&~r)
        for d in range(3):
            assert possible(all_worlds,d)==(len(maxima(target))<=d)
            checked+=1
    print(checked,"bounded budget decisions, all source subsets and predicate columns")
