"""Feedback policies with exact certificates for a discrete progress model."""
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt

from ancestry import Extension
from portfolio import full_id
from visibility import syntax


SCALE = 10**12
TILTS = tuple(Fraction(19, 20)**j for j in range(9))


@dataclass(frozen=True)
class Game:
    # Entry i-1 of each action is the parent of vertex i. Include () for idle.
    actions: tuple[tuple[int, ...], ...]
    survival: Fraction
    blocks: int
    budget: int


@dataclass(frozen=True)
class Entry:
    units: int
    action: int
    spread: int


@dataclass(frozen=True)
class _Wave:
    cost: int
    leaves: tuple[int, ...]
    depth: tuple[int, ...]
    mean: Fraction
    moments: tuple[Fraction, ...]


def _wave(parents, p):
    if (type(parents) is not tuple or len(parents) > 24
            or any(type(a) is not int or not 0 <= a < i
                   for i, a in enumerate(parents, 1))):
        raise ValueError("invalid parent vector")
    depth = [0]
    for parent in parents:
        depth.append(1 + depth[parent])
    leaves = sorted(set(range(1, len(depth))) - set(parents))
    # For each threshold, ignore shallower leaves. At a paid vertex, the
    # probability of missing all eligible paths includes failure of that vertex.
    tails = []
    for level in range(1, max(depth) + 1):
        miss = [Fraction(1)] * len(depth)
        for i in leaves:
            if depth[i] >= level:
                miss[i] = Fraction(0)
        for i in reversed(range(1, len(depth))):
            miss[parents[i-1]] *= 1 - p + p * miss[i]
        tails.append(1 - miss[0])
    moments = tuple(1 - (1 - x) * sum(x**i * hit for i, hit in enumerate(tails))
                    for x in TILTS)
    return _Wave(len(parents) + len(leaves), tuple(leaves), tuple(depth), sum(tails, Fraction(0)), moments)


def _menu(game):
    if (type(game) is not Game or type(game.blocks) is not int
            or not 1 <= game.blocks <= 12 or type(game.budget) is not int
            or not 0 <= game.budget <= 64 or type(game.actions) is not tuple
            or not 1 <= len(game.actions) <= 12 or type(game.survival) is not Fraction
            or not 0 < game.survival < 1 or game.survival.denominator.bit_length() > 32):
        raise ValueError("expected a small exact game")
    waves = tuple(_wave(a, game.survival) for a in game.actions)
    if () not in game.actions:
        raise ValueError("include the idle action")
    return waves


def _product(table, blocks, budget, j, spread):
    if blocks == 1:
        return SCALE**2
    row = table[blocks - 1, budget]
    return row[j - spread].units * row[j + spread].units


def certify(game):
    """Return sufficient local inequalities indexed by remaining blocks and budget."""
    menu = _menu(game)
    rows = {}
    for k in range(1, game.blocks + 1):
        for b in range(game.budget + 1):
            row = []
            for j in range(len(TILTS)):
                best = None
                for i, wave in enumerate(menu):
                    if wave.cost > b:
                        continue
                    moment = wave.moments[j]
                    for r in range(min(j + 1, len(TILTS) - j)):
                        product = _product(rows, k, b - wave.cost, j, r)
                        squared = product * moment.numerator**2
                        units = 1 + isqrt(squared - 1) // moment.denominator
                        candidate = (units, i, r)
                        if best is None or candidate < best:
                            best = candidate
                row.append(Entry(*best))
            rows[k, b] = tuple(row)
    return rows


def _verified(game, table):
    menu = _menu(game)
    size = game.blocks * (game.budget + 1)
    if type(table) is not dict or len(table) != size:
        raise ValueError("wrong table size")
    copy = {}
    for k in range(1, game.blocks + 1):
        for b in range(game.budget + 1):
            row = table.get((k, b))
            if type(row) is not tuple or len(row) != len(TILTS):
                raise ValueError("missing certificate row")
            entries = []
            for j, entry in enumerate(row):
                if type(entry) is not Entry:
                    raise ValueError("missing certificate entry")
                u, i, r = entry.units, entry.action, entry.spread
                if (any(type(x) is not int for x in (u, i, r))
                        or not 1 <= u <= SCALE or not 0 <= i < len(menu)
                        or not 0 <= r <= j or j + r >= len(TILTS)):
                    raise ValueError("invalid certificate entry")
                wave = menu[i]
                if wave.cost > b:
                    raise ValueError("unaffordable action")
                # No optimizer or root rounding is needed to verify a witness.
                product = _product(copy, k, b - wave.cost, j, r)
                num, den = wave.moments[j].as_integer_ratio()
                if (u * den)**2 < product * num**2:
                    raise ValueError("understated failure bound")
                entries.append(Entry(u, i, r))
            copy[k, b] = tuple(entries)
    return menu, copy


def _choice(row, target, repeat):
    return min((Fraction(e.units, SCALE)**repeat / x**target, e.action)
               for x, e in zip(TILTS, row))


def _limits(target, repeat):
    if (type(target) is not int or type(repeat) is not int
            or not 1 <= target <= 4096 or not 1 <= repeat <= 256):
        raise ValueError("expected a positive small target and repetition count")


def bound(game, table, target, *, repeat=1):
    """Check the full witness and return an upper bound on missing the target."""
    _limits(target, repeat)
    _, rows = _verified(game, table)
    return _choice(rows[game.blocks, game.budget], target, repeat)[0]


@dataclass(frozen=True)
class Receipt:
    action: int
    base: str
    extensions: tuple[Extension, ...]
    faults: tuple[tuple[str, tuple[str, ...]], ...]
    chosen: str
    progress: int


@dataclass(frozen=True)
class Run:
    failure_bound: Fraction
    work: int
    progress: int
    final: str
    waves: tuple[Receipt, ...]


def run(game, table, target, root, paths, extend, *, repeat=1, inspect=syntax):
    """Bind a complete wave before checking every leaf. Only clean leaves advance."""
    _limits(target, repeat)
    menu, rows = _verified(game, table)
    if type(root) is not str or not full_id(root) or isinstance(paths, str):
        raise ValueError("expected a saved root and a panel of paths")
    panel = tuple(paths)
    if (not panel or any(type(p) is not str or not p for p in panel)
            or len(set(panel)) != len(panel)):
        raise ValueError("expected distinct path names")

    b = game.budget
    estimate, _ = _choice(rows[game.blocks, b], target, repeat)
    base = root
    seen = {root}
    progress = work = 0
    trace = []
    for k in range(game.blocks, 0, -1):
        cap, index = _choice(rows[k, b], target - progress, repeat)
        if cap == 1:
            # Any continuation respects this vacuous bound. Prefer progress.
            index = max((i for i, a in enumerate(menu) if a.cost <= b),
                        key=lambda i: (menu[i].mean, -menu[i].cost))
        wave = menu[index]
        b -= wave.cost
        for _ in range(repeat):
            saved = [base]
            extensions = []
            for source in game.actions[index]:
                parent = saved[source]
                serial = len(seen)
                e = extend(parent, serial)
                if (type(e) is not Extension or type(e.index) is not int
                        or e.index != serial or type(e.parent) is not str
                        or e.parent != parent or type(e.saved) is not str
                        or not full_id(e.saved) or e.saved in seen):
                    raise ValueError("missing, repeated or misbound extension")
                extensions.append(e)
                saved.append(e.saved)
                seen.add(e.saved)
            best = 0
            faults = []
            for i in wave.leaves:
                labels = inspect(saved[i], panel)
                if (type(labels) is not dict or set(labels) != set(panel)
                        or any(type(x) is not bool for x in labels.values())):
                    raise ValueError("incomplete check")
                bad = tuple(p for p in panel if labels[p])
                faults.append((saved[i], bad))
                if not bad and wave.depth[i] > wave.depth[best]:
                    best = i
            depth = wave.depth[best]
            trace.append(Receipt(index, base, tuple(extensions), tuple(faults),
                                 saved[best], depth))
            base = saved[best]
            work += wave.cost
            progress += depth
            if progress >= target:
                return Run(estimate, work, progress, base, tuple(trace))
    return Run(estimate, work, progress, base, tuple(trace))
