"""Smallest touched regions of guarded repairs under exact prefix reuse."""
from dataclasses import dataclass

from divide import finish
from guards import Leaf, Original, Plan, Region, _roots, compose, prefixes
from realize import _parking, possible


@dataclass(frozen=True)
class Support:
    forced: tuple[bytes, ...]
    repair: Plan
    # If present these two witnesses admit no common smaller repair.
    alternative: Plan | None = None

    @property
    def least(self):
        return self.alternative is None


def contained(small, large):
    """Inclusion between sets of paths comparable to the given antichains."""
    roots = set(large)
    return all(r in roots or not roots.isdisjoint(prefixes(r)) for r in small)


def solve(p, target):
    """None if P cannot be a prefix. Otherwise return support and witnesses."""
    whole = finish(p, target)
    if whole is None:
        return None
    tests = dict(whole.inputs)
    needed = set(target.roots)-set(p.roots)
    needed.update(path for path, _ in whole.updates())
    needed.update(path for path, v in p.outputs if isinstance(v, Original)
                  and isinstance(tests.get(path), Leaf))
    forced = _roots(needed)

    def restrict(roots):
        region = Region(roots)
        ins = tuple(e for e in whole.inputs if e[0] in region)
        outs = tuple(e for e in whole.outputs if e[0] in region)
        x = Plan(roots, ins, outs)
        if compose(p, x) != target:
            raise AssertionError("insufficient support")
        return x

    tight = restrict(forced)
    if possible(tight):
        return Support(forced, tight)

    if forced[0] not in set(target.roots)-set(p.roots):
        raise AssertionError("single changed endpoint cannot carry two variables")
    common = sorted(set(target.roots).intersection(p.roots))
    occupied = dict(p.outputs)
    choices = []
    for r in common:
        if r in occupied:
            choices.append(r)
        else:
            pool = _parking(whole, r)
            choices.extend([next(pool), next(pool)])
        if len(choices) >= 2:
            break
    results = [restrict(_roots((*forced, q))) for q in choices[:2]]
    if not results or not all(map(possible, results)):
        raise AssertionError("missing scratch support")
    return Support(forced, *results)
