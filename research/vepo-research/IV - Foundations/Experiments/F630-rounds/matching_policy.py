"""Exact finite-round planning under a uniform matching of comparison errors."""

from dataclasses import dataclass
from fractions import Fraction
from math import comb

from anchor_audit import _edges
from change_point import _validate


@dataclass(frozen=True)
class Decision:
    probability: Fraction | None
    anchors: tuple[int, ...]
    next_anchors: tuple[int, ...]
    pairs: tuple[tuple[str, str], ...]


def _choice(m, r, d, previous):
    # m hidden pairs, r affordable misses, d positions left unbought.
    k = 2 * m + r
    n = k + d
    if not previous or m == 0:
        return Fraction(comb(k, 2 * m), comb(n, 2 * m)), k
    best = Fraction(-1)
    for b in range(1, k + 1):
        total = Fraction()
        for misses in range(min(b, r) + 1):
            for whole in range(m + 1):
                split = b - misses - 2 * whole
                if 0 <= split <= m - whole:
                    count = (comb(d + r, misses) * comb(m, whole)
                             * comb(m - whole, split) * (1 << split))
                    total += count * previous[m - whole - split][r - misses][0]
        value = total / comb(n, b)
        if value > best:
            best, size = value, b
    return best, size


@dataclass(frozen=True)
class Policy:
    history: tuple[str, ...]
    cut: int
    faults: int
    stars: int
    _tables: tuple

    def _next(self, anchors, errors, members, remaining):
        n = len(self.history)
        chosen = set(anchors)
        slots = self.stars - len(anchors)
        pending = tuple(sorted(members - chosen))
        hidden = self.faults - errors
        if hidden < 0 or n - len(anchors) - len(pending) < 2 * hidden:
            return Decision(None, anchors, (), ())
        slack = slots - len(pending) - 2 * hidden
        if not slots:
            return Decision(Fraction(int(slack == 0)), anchors, (), ())
        if slack < 0:
            # All policies lose in this history. Finish in one batch.
            value, fresh = Fraction(), slots
        else:
            value, fresh = self._tables[remaining - 1][hidden][slack]
        available = (i for i in range(n) if i not in chosen and i not in members)
        batch = (pending + tuple(available)[:fresh])[:slots]
        combined = anchors + batch
        edges = tuple(_edges(n, combined))
        skip = len(anchors) * n - len(anchors) * (len(anchors) + 1) // 2
        pairs = tuple((self.history[i], self.history[j]) for i, j in edges[skip:])
        return Decision(value, anchors, batch, pairs)

    def decide(self, transcript=()):
        """Replay ordered answer batches. None probability means model divergence."""
        if type(transcript) is not tuple or len(transcript) > len(self._tables):
            raise ValueError("invalid batch transcript")
        index = {x: i for i, x in enumerate(self.history)}
        anchors = ()
        errors = 0
        members = set()
        remaining = len(self._tables)
        decision = self._next(anchors, errors, members, remaining)
        for answers in transcript:
            if (not decision.pairs or type(answers) is not tuple
                    or len(answers) != len(decision.pairs)
                    or any(type(x) is not int or x not in (0, 1) for x in answers)):
                raise ValueError("expected one binary answer per requested pair")
            anchors += decision.next_anchors
            remaining -= 1
            conflict = False
            for (a, b), x in zip(decision.pairs, answers):
                i, j = index[a], index[b]
                if x != (i < self.cut <= j):
                    if i in members or j in members:
                        conflict = True
                    errors += 1
                    members.update((i, j))
            decision = (Decision(None, anchors, (), ()) if conflict else
                        self._next(anchors, errors, members, remaining))
        return decision


def build(history, cut, *, faults, stars, batches, max_work):
    """Plan whole stars for one known baseline cut and exactly faults flips."""
    _validate(history, ())
    n = len(history)
    if (any(type(x) is not int for x in (cut, faults, stars, batches, max_work))
            or not 0 < cut < n or faults < 1 or not 2 * faults + 1 <= stars <= n - faults - 2
            or not 1 <= batches <= stars):
        raise ValueError("invalid cut, fault count, star budget or batch limit")
    misses = stars - 2 * faults
    if batches * stars * (faults + 1)**2 * (misses + 1)**2 > max_work:
        raise ValueError("policy allowance exceeded")
    tables = []
    for _ in range(batches):
        previous = tables[-1] if tables else ()
        tables.append(tuple(tuple(_choice(m, r, n - stars, previous)
                                  for r in range(misses + 1)) for m in range(faults + 1)))
    return Policy(history, cut, faults, stars, tuple(tables))
