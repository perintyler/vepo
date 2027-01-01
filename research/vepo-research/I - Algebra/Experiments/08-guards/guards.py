"""Exact transactional edits of finite prefix-free byte paths.

A Plan describes all input and output leaves comparable with its roots.
Other leaves pass through. None denotes the everywhere-failing function.
No file access, repository mutations, or claims about observable intermediate states.
"""
from dataclasses import dataclass
from enum import Enum, auto
from typing import Iterable


@dataclass(frozen=True)
class Leaf:
    mode: int
    oid: bytes


class Guard(Enum):
    ANY = auto()
    PRESENT = auto()
    ABSENT = auto()


@dataclass(frozen=True)
class Original:
    path: bytes


type Test = Guard | Leaf
type Term = Original | Leaf
type Tree = dict[bytes, Leaf]


def prefixes(path: bytes):
    for i, char in enumerate(path):
        if char == 47:
            yield path[:i]


class Region:
    """Set of paths comparable with at least one root, including equality."""

    def __init__(self, roots: tuple[bytes, ...]):
        self.points = set(roots)
        self.above = {a for p in roots for a in prefixes(p)}

    def __contains__(self, path: bytes) -> bool:
        return (path in self.points or path in self.above or
                any(a in self.points for a in prefixes(path)))


@dataclass(frozen=True)
class Plan:
    """Construct with put, delete, move, compose or compile_edits."""
    roots: tuple[bytes, ...] = ()
    inputs: tuple[tuple[bytes, Test], ...] = ()
    outputs: tuple[tuple[bytes, Term], ...] = ()

    def updates(self) -> tuple[tuple[bytes, Term | None], ...]:
        """Simultaneous assignments after validation. None removes a path."""
        before = {p: (v if isinstance(v, Leaf) else Original(p)) for p, v in self.inputs}
        after = dict(self.outputs)
        return tuple((p, after.get(p)) for p in sorted(before.keys() | after.keys())
                     if before.get(p) != after.get(p))

    def lost(self) -> tuple[bytes, ...]:
        """Original values (including optional absence) needed for undo."""
        kept = {v.path for _, v in self.outputs if isinstance(v, Original)}
        return tuple(p for p, v in self.inputs if not isinstance(v, Leaf) and p not in kept)


def _valid(path: bytes):
    if not isinstance(path, bytes) or not all(path.split(b'/')):
        raise ValueError("expected nonempty byte path components")


def _roots(paths: Iterable[bytes]) -> tuple[bytes, ...]:
    paths = set(paths)
    return tuple(sorted(p for p in paths if not any(a in paths for a in prefixes(p))))


def _input(path: bytes, test: Test):
    _valid(path)
    if not isinstance(test, (Guard, Leaf)):
        raise TypeError(test)
    return () if test is Guard.ABSENT else ((path, test),)


def put(path: bytes, leaf: Leaf, test: Test = Guard.ANY) -> Plan:
    if not isinstance(leaf, Leaf):
        raise TypeError(leaf)
    return Plan((path,), _input(path, test), ((path, leaf),))


def delete(path: bytes, test: Test = Guard.PRESENT) -> Plan:
    if test in (Guard.ANY, Guard.ABSENT):
        raise ValueError("deletion requires a leaf")
    return Plan((path,), _input(path, test))


def move(src: bytes, dst: bytes, test: Test = Guard.PRESENT) -> Plan:
    """Require exact vacancy at dst. Remove src before checking tree shape."""
    _valid(dst)
    if src == dst:
        raise ValueError("move requires distinct paths")
    inputs = delete(src, test).inputs
    term = Original(src) if test is Guard.PRESENT else test
    return Plan(_roots((src, dst)), inputs, ((dst, term),))


def compose(left: Plan | None, right: Plan | None) -> Plan | None:
    """Run left then right. Unify the intermediate tree only where constrained."""
    if left is None or right is None:
        return None
    a, b = Region(left.roots), Region(right.roots)
    inputs = dict(left.inputs)
    middle = dict(left.outputs)
    needed = dict(right.inputs)

    # Every intermediate leaf in the second region needs an input slot there.
    if any(p in b and p not in needed for p in middle):
        return None
    for p, test in needed.items():
        if p not in a:
            inputs[p] = test
        elif p not in middle:
            if test is not Guard.ANY:
                return None
        elif isinstance(test, Leaf):
            value = middle[p]
            if isinstance(value, Original):
                inputs[value.path] = test
            elif value != test:
                return None

    # Variables occur at most once. A refined variable in the left output
    # was consumed on the overlap. A right variable comes from a PRESENT guard.
    outputs = {p: v for p, v in middle.items() if p not in b}
    for p, value in right.outputs:
        if isinstance(value, Original):
            value = middle.get(value.path, value)
        outputs[p] = value
    return Plan(_roots(left.roots + right.roots),
                tuple(sorted(inputs.items())), tuple(sorted(outputs.items())))


def compile_edits(edits: Iterable[Plan | None]) -> Plan | None:
    """Balanced composition avoids repeated scans of a growing prefix."""
    level = list(edits)
    if not level:
        return Plan()
    while len(level) > 1:
        merged = [compose(x, y) for x, y in zip(level[::2], level[1::2])]
        if len(level) % 2:
            merged.append(level[-1])
        level = merged
    return level[0]


def apply(plan: Plan | None, tree: Tree) -> Tree | None:
    """Reference executor on a valid snapshot. Reject atomically."""
    if plan is None:
        return None
    region = Region(plan.roots)
    inputs = dict(plan.inputs)
    if any(p in region and p not in inputs for p in tree):
        return None
    for p, test in inputs.items():
        if test is Guard.PRESENT and p not in tree:
            return None
        if isinstance(test, Leaf) and tree.get(p) != test:
            return None
    result = tree.copy()
    for p, value in plan.updates():
        if value is None:
            result.pop(p, None)
        else:
            result[p] = tree[value.path] if isinstance(value, Original) else value
    return result


def undo(plan: Plan, result: Tree, saved: dict[bytes, Leaf | None]) -> Tree:
    """Given this plan's successful result and its lost input slots, restore input."""
    restored = result.copy()
    for p, value in plan.outputs:
        del restored[p]
    for p, value in plan.outputs:
        if isinstance(value, Original):
            restored[value.path] = result[p]
    for p, test in plan.inputs:
        if isinstance(test, Leaf):
            restored[p] = test
        elif p not in restored and saved[p] is not None:
            restored[p] = saved[p]
    return restored


def separate(left: Plan | None, right: Plan | None) -> Tree | None:
    """Return a valid distinguishing input, or None for exact equality.

    Synthetic typed values are fresh symbols, not repository object addresses.
    """
    if left == right:
        return None
    choices = [p for p in (left, right) if p is not None]
    constants = {v for plan in choices for _, v in plan.inputs + plan.outputs
                 if isinstance(v, Leaf)}

    def example(plan, optional=False):
        result = {}
        i = 0
        for path, test in plan.inputs:
            if isinstance(test, Leaf):
                result[path] = test
            elif optional or test is Guard.PRESENT:
                while True:
                    i += 1
                    value = Leaf(0o100644, str(i).encode())
                    if value not in constants:
                        result[path] = value
                        break
        return result

    if len(choices) == 1:
        return example(choices[0])
    for a, b in (choices, choices[::-1]):
        if a.roots == b.roots:
            continue
        region = Region(b.roots)
        for root in a.roots:
            if root in region.points or any(p in region.points for p in prefixes(root)):
                continue
            forbidden = dict(a.inputs)
            i = 0
            while True:
                child = root + b'/' + str(i).encode()
                if child not in region and child not in forbidden:
                    return example(b) | {child: Leaf(0o100644, b'new')}
                i += 1
    for plan in choices:
        for optional in (False, True):
            tree = example(plan, optional)
            if apply(left, tree) != apply(right, tree):
                return tree
    raise AssertionError("noncanonical plan")
