"""Plan shared development paths before observing any terminal check. See ANCESTRY.md."""
from dataclasses import dataclass
from fractions import Fraction
from math import exp, fsum, log, log1p, prod

from portfolio import full_id
from visibility import syntax


@dataclass(frozen=True)
class Plan:
    # Vertex zero is the free root. Entry i-1 gives the parent of vertex i.
    parents: tuple[int, ...]
    leaves: tuple[int, ...]
    cost: int
    failure: Fraction


def plan(depth, budget, survival, *, fee=0):
    """Minimize all-failed probability on a fixed grid, with exact rational inputs."""
    if (any(type(x) is not int for x in (depth, budget, fee))
            or depth < 1 or fee < 0 or not depth + fee <= budget <= 256
            or type(survival) is not Fraction or not 0 < survival < 1
            or survival.denominator.bit_length() > 64):
        raise ValueError("expected a feasible small budget and exact stage probability")
    # At zero remaining steps pay one terminal fee. Otherwise place a component
    # of cost at most j first and spend the remainder on independent starts.
    prev = [Fraction(i < fee) for i in range(budget + 1)]
    splits = [None]
    for h in range(1, depth + 1):
        fail = [Fraction(1)] * (budget + 1)
        first = [0] * (budget + 1)
        minimum = h + fee
        component = [1 - survival + survival * x for x in prev]
        for i in range(minimum, budget + 1):
            fail[i], first[i] = min(
                (component[j - 1] * fail[i - j], j) for j in range(minimum, i + 1)
            )
        splits.append(first)
        prev = fail

    parents = []
    leaves = []

    def build(parent, h, ticks):
        while j := splits[h][ticks]:
            parents.append(parent)
            node = len(parents)
            if h == 1:
                leaves.append(node)
            else:
                build(node, h - 1, j - 1)
            ticks -= j

    build(0, depth, budget)
    cost = len(parents) + fee * len(leaves)
    return Plan(tuple(parents), tuple(leaves), cost, prev[budget])


@dataclass(frozen=True)
class Component:
    stem: float
    # Ordered from the first fork toward the leaves. Each fork doubles width.
    lengths: tuple[float, ...]
    rate: float


def component(height, *, price=0):
    """Numerical F110 optimum in continuous hazard units per paid unit of work."""
    if (type(height) not in (float, int) or not 0.01 <= height <= 12
            or type(price) not in (float, int) or not 0 <= price <= 10000):
        raise ValueError("height outside [0.01, 12] or price outside [0, 10000]")
    best = Component(float(height), (), -log1p(-exp(-height)) / (height + price))
    for levels in range(1, 2 + int(height / log(2))):
        count = 2 ** levels

        def profile(tip):
            # tip = log(b), where b is the terminal mass in F110.
            ratios = [exp(-tip) / 2 ** i for i in range(1, levels)]
            bottom = [tip] + [log(4 * (1 - r)) for r in ratios]
            stem = height - fsum(bottom)
            c = stem + count * price + fsum(
                x * (count >> i) for i, x in enumerate(bottom)
            )
            scale = exp(height) / prod(1 - r for r in ratios)
            derivative = scale * (1 - fsum(r / (1 - r) for r in ratios)) - count
            a = (scale - count) * exp(tip) + 1
            return stem, bottom, c, derivative, a

        def boundary(lo, hi, before):
            for _ in range(54):
                mid = (lo + hi) / 2
                if before(mid):
                    lo = mid
                else:
                    hi = mid
            return lo

        if profile(0)[0] <= 0:
            break
        end = boundary(0., height, lambda t: profile(t)[0] > 0)
        start = boundary(0., end, lambda t: profile(t)[3] < 0)

        def surplus(tip):
            _, _, cost, _, a = profile(tip)
            return a * log1p((count * exp(tip) - 1) / a) - cost

        # A strict maximum can only occur on the increasing branch of surplus.
        # A zero stem decomposes into independent components. Zero tips contract.
        if surplus(start) < 0 < surplus(end):
            tip = boundary(start, end, lambda t: surplus(t) < 0)
            stem, bottom, cost, _, _ = profile(tip)
            success = 1.
            for length in bottom:
                child = success * exp(-length)
                success = child * (2 - child)
            rate = -log1p(-success * exp(-stem)) / cost
            if rate > best.rate:
                best = Component(stem, tuple(reversed(bottom)), rate)
    return best


@dataclass(frozen=True)
class Extension:
    index: int
    parent: str
    saved: str


@dataclass(frozen=True)
class Trial:
    root: str
    extensions: tuple[Extension, ...]
    # Every checked leaf is present, with its tuple of named faults.
    checks: tuple[tuple[str, tuple[str, ...]], ...]


def run(root, paths, extend, *, depth, budget, survival, fee=0, inspect=syntax):
    """Bind all nodes using trusted parent receipts before inspecting any leaf."""
    if type(root) is not str or not full_id(root) or isinstance(paths, str):
        raise ValueError("expected a saved root ID and a panel of paths")
    panel = tuple(paths)
    if (not panel or any(type(p) is not str or not p for p in panel)
            or len(set(panel)) != len(panel)):
        raise ValueError("expected unique path names")
    schedule = plan(depth, budget, survival, fee=fee)
    saved = [root]
    seen = {root}
    extensions = []
    for index, source in enumerate(schedule.parents, 1):
        parent = saved[source]
        receipt = extend(parent, index)
        if (type(receipt) is not Extension or type(receipt.index) is not int
                or receipt.index != index or type(receipt.parent) is not str
                or receipt.parent != parent or type(receipt.saved) is not str
                or not full_id(receipt.saved) or receipt.saved in seen):
            raise ValueError("missing, repeated or misbound extension")
        extensions.append(receipt)
        saved.append(receipt.saved)
        seen.add(receipt.saved)
    checks = []
    for leaf in schedule.leaves:
        target = saved[leaf]
        labels = inspect(target, panel)
        if (type(labels) is not dict or set(labels) != set(panel)
                or any(type(label) is not bool for label in labels.values())):
            raise ValueError("incomplete terminal receipt")
        checks.append((target, tuple(name for name in panel if labels[name])))
    return Trial(root, tuple(extensions), tuple(checks))
