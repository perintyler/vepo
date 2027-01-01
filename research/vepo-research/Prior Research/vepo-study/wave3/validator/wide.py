"""Deterministic wide fixtures with an oracle that enumerates local components."""

from collections import Counter
from itertools import combinations, product
from math import prod
from random import Random


def _value(mask, weights):
    return sum(weight for bit, weight in enumerate(weights) if mask >> bit & 1)


def _factor_index(mask, scope):
    return sum((mask >> bit & 1) << index for index, bit in enumerate(scope))


def _groups(n, layout, selector):
    if selector:
        yield (0,)
    first = int(selector)
    if layout == "woven":
        for start in range(first, n, 6):
            for offset in range(2):
                group = tuple(range(start + offset, min(start + 6, n), 2))
                if group:
                    yield group
        return
    sizes = {
        "single": (1,),
        "pair": (2,),
        "long": (5 if selector else 6,),
        "varied": (1, 5, 2, 3, 4),
    }[layout]
    while first < n:
        for size in sizes:
            if first == n:
                break
            end = min(first + size, n)
            yield tuple(range(first, end))
            first = end


def _problem(n, seed, layout, mode, weight_style, origin_style, selector=False):
    rng = Random(seed)
    groups = tuple(_groups(n, layout, selector))
    factors = []
    for group_id, group in enumerate(groups[int(selector):]):
        if mode in ("free", "empty-u", "empty-f"):
            break
        if mode == "sparse" and group_id % 3:
            continue
        scopes = [group]
        if mode == "chain" and len(group) > 1:
            scopes = list(zip(group, group[1:]))
        if mode == "mixed" and len(group) > 2:
            scopes.append((group[-1], group[0]))
        anchor = rng.getrandbits(n)
        for bits in scopes:
            scope = list(bits) + ([0] if selector else [])
            rng.shuffle(scope)
            scope = tuple(scope)
            local_anchor = _factor_index(anchor, scope)
            if selector:
                selector_flag = 1 << scope.index(0)
                # Each branch has a known passing assignment. Switch
                # alternating block bits so adjacent pair constraints vary.
                switched = set(group[::2]) | {0}
                delta = sum(1 << index for index, bit in enumerate(scope) if bit in switched)
                other_anchor = local_anchor ^ delta
                good_indices = {local_anchor, other_anchor}
            else:
                good_indices = {local_anchor}
            table = []
            for index in range(1 << len(scope)):
                symbol = rng.choice("PPPPUF")
                if index in good_indices:
                    symbol = "P"
                if mode == "chain" and len(bits) == 2:
                    if selector:
                        same_branch = not ((index ^ local_anchor) & selector_flag)
                        target = local_anchor if same_branch else other_anchor
                    else:
                        target = local_anchor
                    if (index ^ target).bit_count() == 1:
                        symbol = rng.choice("UF")
                    else:
                        symbol = "P"
                table.append(symbol)
            factors.append((scope, "".join(table)))
            if group_id % 7 == 0:
                factors.append((scope, "".join(table)))
    factors.append(((), "P"))
    if mode.startswith("empty-"):
        factors.append(((), mode[-1].upper()))
    if mode == "contradiction" and n:
        factors.extend([((n - 1,), "PU"), ((n - 1,), "FP")])
    rng.shuffle(factors)

    if weight_style == "zero":
        weights = [0] * n
    elif weight_style == "tie":
        weights = [rng.choice((-3, 0, 3)) for _ in range(n)]
    elif weight_style == "large":
        weights = [rng.choice((-1, 1)) * ((1 << 180) + rng.randrange(17)) for _ in range(n)]
    elif weight_style == "negative":
        weights = [-rng.randrange(1, 50) for _ in range(n)]
    else:
        weights = [rng.randrange(-50, 51) for _ in range(n)]

    branches = _options(groups, factors, selector)
    total = sum(prod(map(len, branch)) for branch in branches)
    origin = {
        "zero": 0,
        "one": min(1, (1 << n) - 1),
        "last": max(0, total - 1),
        "middle": total // 2,
        "boundary": min(total, (1 << n) - 1),
        "maximum": (1 << n) - 1,
        "random": rng.getrandbits(n),
    }[origin_style]
    return (n, factors, weights, origin), groups, branches


def _options(groups, factors, selector):
    owner = {bit: index for index, group in enumerate(groups) for bit in group}
    local = [[] for _ in groups]
    for scope, table in factors:
        if not scope and table != "P":
            return []
        if scope:
            candidates = {owner[bit] for bit in scope if not selector or bit != 0}
            if len(candidates) > 1:
                raise ValueError("factor couples separate groups")
            local[next(iter(candidates), 0)].append((scope, table))
    branches = []
    for fixed in (0, 1) if selector else (0,):
        branch = []
        for index, group in enumerate(groups):
            masks = [
                sum(bit_value << bit for bit_value, bit in zip(bits, group))
                for bits in product((0, 1), repeat=len(group))
            ]
            if selector and index == 0:
                masks = [fixed]
            branch.append([
                mask for mask in masks
                if all(table[_factor_index(mask | fixed, scope)] == "P" for scope, table in local[index])
            ])
        if all(branch):
            branches.append(branch)
    return branches


def _ordered(n, owner, branches, origin, *, select):
    pending = [(list(branch), prod(map(len, branch))) for branch in branches]
    if select and origin >= sum(count for _, count in pending):
        return None
    result = 0
    for bit in reversed(range(n)):
        flag = 1 << bit
        index = owner[bit]
        partitions = []
        zero_count = 0
        for groups, count in pending:
            options = groups[index]
            zero = [mask for mask in options if not mask & flag]
            one = [mask for mask in options if mask & flag]
            other_count = count // len(options)
            partitions.append((groups, zero, one, other_count))
            zero_count += len(zero) * other_count
        use_one = origin >= zero_count if select else bool(origin & flag)
        if use_one:
            if select:
                origin -= zero_count
                result |= flag
            else:
                result += zero_count
        pending = []
        for groups, zero, one, other_count in partitions:
            options = one if use_one else zero
            if options:
                groups[index] = options
                pending.append((groups, len(options) * other_count))
        if not pending:
            break
    return result


def _top(candidates):
    return sorted(candidates, key=lambda item: (-item[0], item[1]))[:5]


def _put_best(bests, key, utility, mask):
    if key not in bests or (-utility, mask) < (-bests[key][0], bests[key][1]):
        bests[key] = (utility, mask)


def _branch(n, weights, origin, groups, masks_by_group):
    total = prod(map(len, masks_by_group))
    options = [
        [(mask, _value(mask, weights), (mask ^ (origin & sum(1 << bit for bit in group))).bit_count())
         for mask in masks]
        for group, masks in zip(groups, masks_by_group)
    ]
    hist = {0: 1}
    top = [(0, 0)]
    bests = {0: (0, 0)}
    singles = [0] * n
    pairs = [[0] * n for _ in range(n)]
    opposite = [None] * n
    group_max = [max(utility for _, utility, _ in choices) for choices in options]
    maximum = sum(group_max)
    count, moment, squared = 1, 0, 0
    for index, (group, choices) in enumerate(zip(groups, options)):
        size = len(choices)
        multiplier = total // size
        for bit in group:
            flag = 1 << bit
            singles[bit] = sum(bool(mask & flag) for mask, _, _ in choices)
            pairs[bit][bit] = singles[bit] * multiplier
            flipped = [
                utility for mask, utility, _ in choices if (mask ^ origin) & flag
            ]
            if flipped:
                opposite[bit] = maximum - group_max[index] + max(flipped)
        for first, second in combinations(group, 2):
            both = (1 << first) | (1 << second)
            joint = sum(mask & both == both for mask, _, _ in choices)
            pairs[first][second] = pairs[second][first] = joint * multiplier

        local_hist = Counter(distance for _, _, distance in choices)
        next_hist = Counter()
        for distance, multiplicity in hist.items():
            for added, local_count in local_hist.items():
                next_hist[distance + added] += multiplicity * local_count
        hist = next_hist

        top = _top(
            (utility + added_utility, mask | added_mask)
            for utility, mask in top
            for added_mask, added_utility, _ in choices
        )
        local_bests = {}
        for mask, utility, distance in choices:
            _put_best(local_bests, distance, utility, mask)
        next_bests = {}
        for distance, (utility, mask) in bests.items():
            for added, (added_utility, added_mask) in local_bests.items():
                _put_best(next_bests, distance + added, utility + added_utility, mask | added_mask)
        bests = next_bests

        local_moment = sum(utility for _, utility, _ in choices)
        local_squared = sum(utility * utility for _, utility, _ in choices)
        squared = size * squared + 2 * moment * local_moment + count * local_squared
        moment = size * moment + count * local_moment
        count *= size

    for first, second in combinations(range(len(groups)), 2):
        multiplier = total // (len(options[first]) * len(options[second]))
        for bit in groups[first]:
            for other in groups[second]:
                joint = singles[bit] * singles[other] * multiplier
                pairs[bit][other] = pairs[other][bit] = joint
    return hist, top, opposite, pairs, bests, moment, squared


def _expected(args, groups, branches):
    n, _, weights, origin = args
    owner = {bit: index for index, group in enumerate(groups) for bit in group}
    hist = Counter()
    top = []
    opposite = [None] * n
    pairs = [[0] * n for _ in range(n)]
    bests = {}
    moment = squared = 0
    for branch in branches:
        part_hist, part_top, part_opp, part_pairs, part_best, part_sum, part_square = (
            _branch(n, weights, origin, groups, branch)
        )
        hist.update(part_hist)
        top = _top(top + part_top)
        for bit, value in enumerate(part_opp):
            if value is not None and (opposite[bit] is None or value > opposite[bit]):
                opposite[bit] = value
        for bit, row in enumerate(part_pairs):
            for other, number in enumerate(row):
                pairs[bit][other] += number
        for distance, (utility, mask) in part_best.items():
            _put_best(bests, distance, utility, mask)
        moment += part_sum
        squared += part_square
    return {
        "E": _ordered(n, owner, branches, origin, select=True),
        "F": _ordered(n, owner, branches, origin, select=False),
        "G": tuple(hist[distance] for distance in range(n + 1)),
        "H": tuple(mask for _, mask in top),
        "I": tuple(opposite),
        "J": tuple(map(tuple, pairs)),
        "K": tuple(bests.get(distance, (None, None))[1] for distance in range(n + 1)),
        "L": (moment, squared),
    }


_CONFIGS = (
    (0, 1, "single", "free", "zero", "zero", False),
    (128, 2, "single", "free", "zero", "maximum", False),
    (127, 3, "single", "free", "large", "random", False),
    (128, 4, "long", "mixed", "large", "middle", False),
    (120, 5, "long", "mixed", "tie", "last", False),
    (123, 6, "woven", "mixed", "negative", "boundary", False),
    (111, 7, "woven", "mixed", "zero", "random", True),
    (128, 8, "long", "mixed", "tie", "last", True),
    (128, 9, "long", "chain", "large", "middle", True),
    (125, 10, "varied", "mixed", "mixed", "random", True),
    (117, 11, "woven", "sparse", "mixed", "middle", False),
    (93, 12, "pair", "chain", "tie", "one", False),
    (126, 13, "long", "contradiction", "large", "random", False),
    (128, 14, "single", "empty-u", "mixed", "zero", False),
    (128, 15, "single", "empty-f", "zero", "maximum", False),
    (128, 16, "long", "chain", "zero", "zero", False),
)


def cases():
    for config in _CONFIGS:
        args, groups, branches = _problem(*config)
        yield args, _expected(args, groups, branches)
