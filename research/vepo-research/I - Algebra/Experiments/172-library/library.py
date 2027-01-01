"""Optimal fixed-target repair libraries for nested sets of verified roots."""
from dataclasses import dataclass

from guards import Guard, Leaf, Plan, compose
from realize import validate


@dataclass(frozen=True)
class Box:
    changed: frozenset
    tested: frozenset

    def accepts(self, mask):
        return self.changed <= mask <= self.tested

    def conflicts(self, other):
        return not (self.changed <= other.tested and other.changed <= self.tested)


@dataclass(frozen=True)
class Library:
    # A prefix i can use repairs[tags[i]]. Witnesses require distinct tags.
    repairs: tuple
    tags: tuple
    witnesses: tuple
    intervals: tuple
    masks: tuple


def _flat(p):
    validate(p)
    roots = set(p.roots)
    if any(k not in roots or not isinstance(v, Leaf) for k, v in p.inputs+p.outputs):
        raise ValueError("expected flat exact plan")
    return roots


def box(p, target):
    roots = _flat(p)
    if not roots <= _flat(target) or p.inputs != tuple(e for e in target.inputs if e[0] in roots):
        raise ValueError("expected individually feasible prefix")
    return Box(frozenset(k for k, _ in p.updates()), frozenset(roots))


def continuation(target, mask):
    """One choice for the full subcube. Bypass only certified root guards."""
    if not set(mask) <= _flat(target):
        raise ValueError("unknown root")
    old = dict(target.inputs)
    tests = tuple((k, Guard.ANY if k in mask else old[k])
                  for k in target.roots if k in mask or k in old)
    return Plan(target.roots, tests, target.outputs)

def nested(prefixes, target):
    """Minimum number of continuations, with a disjoint-interval certificate."""
    prefixes = tuple(prefixes)
    boxes = [box(p, target) for p in prefixes]
    order = sorted(range(len(boxes)), key=lambda i: len(boxes[i].tested))
    first, previous = {}, frozenset()
    intervals = [None]*len(order)
    masks, witnesses, tags = [], [], [None]*len(order)
    selected = -1
    for j, i in enumerate(order):
        row = boxes[i]
        if not previous <= row.tested:
            raise ValueError("tested sets are not nested")
        for key in row.tested-previous:
            first[key] = j
        previous = row.tested
        left = max((first[k] for k in row.changed), default=0)
        intervals[i] = (left, j)
        if selected < left:
            masks.append(previous)
            witnesses.append(i)
            selected = j
        tags[i] = len(masks)-1
    repairs = tuple(continuation(target, m) for m in masks)
    if not all(compose(p, repairs[t]) == target for p, t in zip(prefixes, tags)):
        raise AssertionError("invalid repair")
    return Library(repairs, tuple(tags), tuple(witnesses), tuple(intervals), tuple(masks))
