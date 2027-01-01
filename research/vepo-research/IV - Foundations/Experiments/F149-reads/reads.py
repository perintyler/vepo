"""Bound and execute conditional trials on independent inputs. See READS.md."""
from dataclasses import dataclass
from fractions import Fraction
import json
from math import prod
import re

from portfolio import full_id
from provenance import _round_up
from visibility import syntax


@dataclass(frozen=True)
class Source:
    delta: str
    path: str


@dataclass(frozen=True)
class Read:
    index: int
    zero: "Read | bool"
    one: "Read | bool"


@dataclass(frozen=True)
class Bound:
    static: int
    load: int
    passes: tuple[int, int] | None
    divisor: Fraction
    miss: Fraction


@dataclass(frozen=True)
class Result:
    bound: Bound
    observed: tuple[tuple[Source, bool], ...]
    flags: tuple[bool, ...]


def _size(n):
    if type(n) is not int or not 1 <= n <= 64:
        raise ValueError("expected 1 to 64 inputs")


def circle(n):
    """Flag each marked root if there is any other mark."""
    _size(n)
    roots = []
    for i in range(n):
        tail = False
        for k in reversed(range(1, n)):
            tail = Read((i + k) % n, tail, True)
        roots.append(Read(i, False, tail))
    return tuple(roots)


def _queries(n, trees):
    groups = [[] for _ in range(n)]
    scopes = [set() for _ in range(n)]
    depth = size = 0
    for i, tree in enumerate(trees):
        pending = [(tree, 0, 0)]
        while pending:
            node, zero, one = pending.pop()
            if type(node) is bool and (zero or one):
                continue
            if type(node) is not Read or type(node.index) is not int or not 0 <= node.index < n:
                raise ValueError("expected a nonempty binary read tree with Boolean leaves")
            j = node.index
            bit = 1 << j
            if bit & (zero | one):
                raise ValueError("a path cannot query an input twice")
            size += 1
            if size > 4096:
                raise ValueError("at most 4096 expanded query nodes")
            depth = max(depth, (zero | one).bit_count() + 1)
            groups[j].append((zero, one))
            scopes[j].add(i)
            pending.extend(((node.zero, zero | bit, one), (node.one, zero, one | bit)))
    if sum(len(g)**2 for g in groups) > 1_000_000:
        raise ValueError("too many query pairs")
    return groups, max(map(len, scopes)), depth


def _colors(paths):
    # Within a color, any two paths contradict each other on a prior answer.
    colors = []
    for z, o in paths:
        for group in colors:
            if all((z & b) or (o & a) for a, b in group):
                group.append((z, o))
                break
        else:
            colors.append([(z, o)])
    return len(colors)


def _reverse_fits(n, j, z, o):
    # The first true in descending order is the last mark, or -1 if none.
    # Check all possible last marks consistent with the prior cylinder.
    for last in range(o.bit_length() - 1, n):
        if last >= 0 and z & (1 << last):
            continue
        if j >= last:
            before = -1 << (j + 1)
        else:
            before = (-1 << last) | ((1 << j) - 1)
        if (z | o) & ~before:
            return False
    return True


def _passes(groups):
    first = second = 0
    for j, group in enumerate(groups):
        forward, backward = [], []
        for z, o in group:
            if (z | o) >> j == 0:
                forward.append((z, o))
            elif _reverse_fits(len(groups), j, z, o):
                backward.append((z, o))
            else:
                return None
        first = max(first, _colors(forward))
        second = max(second, _colors(backward))
    return first, second


def _is_circle(n, trees):
    if len(trees) != n:
        return False
    for i, root in enumerate(trees):
        if root.index != i or type(root.zero) is not bool:
            return False
        tail = root.one
        for k in range(1, n):
            if (type(tail) is not Read or tail.index != (i + k) % n
                    or type(tail.one) is not bool):
                return False
            tail = tail.zero
        if type(tail) is not bool:
            return False
    return True


def certify(n, trees, misses):
    """Upper bound the chance of all False given marginal upper bounds."""
    _size(n)
    if type(trees) is not tuple or not 1 <= len(trees) <= 64:
        raise ValueError("expected 1 to 64 trees")
    if (type(misses) is not tuple or len(misses) != len(trees)
            or any(type(p) is not Fraction or not 0 <= p <= 1
                   or p.denominator.bit_length() > 48 for p in misses)):
        raise ValueError("expected one bounded exact no-flag probability per trial")
    groups, static, depth = _queries(n, trees)
    load = max(map(_colors, groups))
    passes = _passes(groups)
    divisor = Fraction(static)
    if depth <= 2:
        divisor = min(divisor, Fraction(load))
    if passes is not None:
        divisor = min(divisor, Fraction(sum(passes)))
    if _is_circle(n, trees):
        # (3 + sqrt(5))/2 < 21/8, avoiding floating-point exponents.
        divisor = min(divisor, Fraction(21, 8))
    bound = _round_up(prod(misses)**divisor.denominator, divisor.numerator)
    return Bound(static, load, passes, divisor, min(bound, min(misses)))


def run(sources, trees, misses, *, inspect=syntax):
    """Evaluate all trees with one stable observation per visited source."""
    if type(sources) is not tuple:
        raise ValueError("expected a tuple of saved sources")
    bound = certify(len(sources), trees, misses)
    for s in sources:
        if (type(s) is not Source or type(s.delta) is not str or not full_id(s.delta)
                or type(s.path) is not str or len(s.path) > 1024
                or not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_./-]*\.py", s.path)
                or any(part in ("", ".", "..") for part in s.path.split("/"))):
            raise ValueError("expected full saved IDs and literal relative Python paths")
    if len(set(sources)) != len(sources):
        raise ValueError("duplicate source")
    seen = {}
    flags = []
    for node in trees:
        while type(node) is Read:
            source = sources[node.index]
            if source not in seen:
                try:
                    label = inspect(source.delta, (source.path,))
                except json.JSONDecodeError as exc:
                    raise ValueError("invalid syntax receipt, check the Slot and saved ID") from exc
                if (type(label) is not dict or set(label) != {source.path}
                        or type(label[source.path]) is not bool):
                    raise ValueError("expected one named Boolean observation")
                seen[source] = label[source.path]
            node = node.one if seen[source] else node.zero
        flags.append(node)
    return Result(bound, tuple(seen.items()), tuple(flags))
