"""Choose independent comparisons when each environment has a fixed offset."""
from dataclasses import dataclass
from fractions import Fraction


def _exact(x):
    if type(x) not in (int, Fraction):
        raise ValueError("expected an integer or Fraction")
    return Fraction(x)


@dataclass(frozen=True)
class Job:
    name: str
    environment: str
    row: tuple


@dataclass(frozen=True)
class Contrast:
    job: str
    reference: str
    row: tuple[Fraction, ...]

    def value(self, readings):
        return _exact(readings[self.job]) - _exact(readings[self.reference])


@dataclass(frozen=True)
class Design:
    jobs: tuple[str, ...]
    contrasts: tuple[Contrast, ...]
    cached_rank: int
    upper: int


def _insert(basis, row):
    for j in range(len(row)):
        if not row[j]:
            continue
        if j not in basis:
            basis[j] = tuple(x / row[j] for x in row)
            return True
        row = tuple(x - row[j] * y for x, y in zip(row, basis[j]))
    return False


def choose(jobs, budget, *, cached=()):
    """Plan fresh jobs and certify target rank gains. See OFFSETS.md."""
    if type(budget) is not int or budget < 0:
        raise ValueError("expected a nonnegative integer budget")
    rows = {}
    groups = {}
    width = None
    for job in jobs:
        if not isinstance(job, Job):
            raise ValueError("expected Job records")
        if any(type(x) is not str or not x for x in (job.name, job.environment)):
            raise ValueError("expected nonempty name and environment strings")
        if job.name in rows:
            raise ValueError("duplicate job name")
        row = tuple(_exact(x) for x in job.row)
        if not row or width not in (None, len(row)):
            raise ValueError("expected a common positive dimension")
        width = len(row)
        rows[job.name] = row
        groups.setdefault(job.environment, []).append(job.name)
    if isinstance(cached, str):
        raise ValueError("expected a collection of job names")
    known = set(cached)
    if not known <= rows.keys():
        raise ValueError("unknown cached job")

    # Contract the span of all comparisons already available.
    basis = {}
    free = []
    paid = {}
    for env, names in groups.items():
        ref = next((name for name in names if name in known), names[0])
        candidates = free if ref in known else paid.setdefault(env, [])
        for name in names:
            if name == ref:
                continue
            row = tuple(x - y for x, y in zip(rows[name], rows[ref]))
            if name in known:
                _insert(basis, row)
            else:
                candidates.append(Contrast(name, ref, row))
    cached_rank = len(basis)

    # Within the greedy order the independent contrasts form nested prefixes.
    independent = []
    for c in free:
        if _insert(basis, c.row):
            independent.append(c)
    bounds = [budget - j for j in range(min(len(paid), budget) + 1)]
    best = 0
    for opened in range(len(bounds)):
        rank = len(independent)
        best = max(best, min(rank, budget - opened))
        gains = {}
        for env, candidates in paid.items():
            trial = basis.copy()
            gains[env] = sum(_insert(trial, c.row) for c in candidates)
        # No s groups can add more than the s largest marginal ranks here.
        top = sorted(gains.values(), reverse=True)
        upper = rank
        for s in range(len(bounds)):
            if s and s <= len(top):
                upper += top[s - 1]
            bounds[s] = min(bounds[s], upper)
        if best == max(bounds) or not top or not top[0]:
            break
        group = paid.pop(max(gains, key=gains.get))
        for c in group:
            if _insert(basis, c.row):
                independent.append(c)

    chosen = tuple(independent[:best])
    needed = dict.fromkeys(name for c in chosen for name in (c.reference, c.job)
                           if name not in known)
    return Design(tuple(needed), chosen, cached_rank, max(bounds))
