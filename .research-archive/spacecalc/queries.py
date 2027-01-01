"""Queries over a single frontier.layers result with signed integer weights.

Only passing paths contribute. Bit i has value 1 << i. The mask order is
numeric and ties in utility go to the lowest mask. See README.md for domains.
"""
from types import MappingProxyType


def passing_prefixes(compiled):
    """Immutable counts on each side of every cut, including the empty prefix."""
    initial, graph = compiled
    prefix_counts = [{0: 1} if initial == "P" else {}]
    for edges in graph:
        current = prefix_counts[-1]
        following = {}
        for src, dst, chosen, local in edges:
            if local == "P" and src in current:
                following[dst] = following.get(dst, 0) + current[src]
        prefix_counts.append(following)

    return tuple(map(MappingProxyType, prefix_counts))


def select(compiled, index):
    return _select(compiled, passing_prefixes(compiled), index)


def _select(compiled, prefix_counts, index):
    initial, graph = compiled
    n = len(graph)
    if initial != "P":
        return None

    rank = index
    if not 0 <= rank < prefix_counts[-1].get(0, 0):
        return None

    # Descend in numeric order by choosing the highest remaining bit first.
    suffix = {0}
    mask = 0
    for bit in range(n - 1, -1, -1):
        sources = (set(), set())
        zero_count = 0
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffix:
                continue
            sources[chosen].add(src)
            if not chosen:
                zero_count += prefix_counts[bit].get(src, 0)
        if rank < zero_count:
            suffix = sources[0]
        else:
            rank -= zero_count
            mask |= 1 << bit
            suffix = sources[1]

    return mask


def rank(compiled, origin):
    initial, graph = compiled
    n = len(graph)
    if initial != "P":
        return 0

    prefix_counts = passing_prefixes(compiled)

    # Work backward from the terminal vertex along the high bits of origin.
    suffix = {0}
    below = 0
    for bit in range(n - 1, -1, -1):
        equal_bit = (origin >> bit) & 1
        previous = set()
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffix:
                continue
            if chosen == equal_bit:
                previous.add(src)
            elif equal_bit:
                below += prefix_counts[bit].get(src, 0)
        suffix = previous

    return below


def distances(compiled, origin):
    initial, graph = compiled
    n = len(graph)
    if initial != "P":
        return (0,) * (n + 1)

    counts = {0: [1]}
    for bit, edges in enumerate(graph):
        following = {}
        origin_bit = (origin >> bit) & 1
        for src, dst, chosen, local in edges:
            if local != "P" or src not in counts:
                continue
            if dst not in following:
                following[dst] = [0] * (bit + 2)
            target = following[dst]
            distance_change = chosen ^ origin_bit
            for distance, count in enumerate(counts[src]):
                target[distance + distance_change] += count
        counts = following

    return tuple(counts[0]) if 0 in counts else (0,) * (n + 1)


def top_five(compiled, weights):
    initial, graph = compiled
    if initial != "P":
        return ()

    # A common suffix adds the same utility and higher mask bits to each prefix.
    best = {0: [(0, 0)]}
    for bit, edges in enumerate(graph):
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            cost = -weights[bit] * chosen
            mask_bit = chosen << bit
            following.setdefault(dst, []).extend(
                (prefix_cost + cost, prefix_mask | mask_bit)
                for prefix_cost, prefix_mask in best[src]
            )
        best = {dst: sorted(candidates)[:5] for dst, candidates in following.items()}

    return tuple(mask for cost, mask in best.get(0, ()))


def opposite(compiled, weights, origin):
    initial, graph = compiled
    n = len(graph)
    if initial != "P":
        return (None,) * n

    prefix_best = [{0: 0}]
    for bit, edges in enumerate(graph):
        previous = prefix_best[-1]
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in previous:
                continue
            candidate = previous[src] + chosen * weights[bit]
            if dst not in following or candidate > following[dst]:
                following[dst] = candidate
        prefix_best.append(following)

    answers = [None] * n
    suffix_best = {0: 0}
    for bit in range(n - 1, -1, -1):
        previous = {}
        prefix = prefix_best[bit]
        opposite = 1 ^ ((origin >> bit) & 1)
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffix_best:
                continue
            candidate = suffix_best[dst] + chosen * weights[bit]
            if src not in previous or candidate > previous[src]:
                previous[src] = candidate
            if chosen == opposite and src in prefix:
                utility = prefix[src] + candidate
                if answers[bit] is None or utility > answers[bit]:
                    answers[bit] = utility
        suffix_best = previous

    return tuple(answers)


def pairs(compiled):
    initial, graph = compiled
    n = len(graph)
    if initial != "P":
        return ((0,) * n,) * n

    suffix_counts = [{} for _ in range(n)] + [{0: 1}]
    for bit in range(n - 1, -1, -1):
        current = suffix_counts[bit]
        following = suffix_counts[bit + 1]
        for src, dst, chosen, local in graph[bit]:
            if local == "P" and dst in following:
                current[src] = current.get(src, 0) + following[dst]

    pairs = [[0] * n for _ in range(n)]
    # Each record holds the prefix count followed by counts selecting each bit.
    prefixes = {0: [1]}
    for bit, edges in enumerate(graph):
        following = {}
        suffix = suffix_counts[bit + 1]
        for src, dst, chosen, local in edges:
            if local != "P" or src not in prefixes or dst not in suffix:
                continue
            source = prefixes[src]
            if dst not in following:
                following[dst] = [0] * (bit + 2)
            target = following[dst]
            for index, count in enumerate(source):
                target[index] += count
            if chosen:
                target[bit + 1] += source[0]
                completions = suffix[dst]
                pairs[bit][bit] += source[0] * completions
                for earlier in range(bit):
                    count = source[earlier + 1] * completions
                    pairs[earlier][bit] += count
                    pairs[bit][earlier] += count
        prefixes = following

    return tuple(tuple(row) for row in pairs)


def best_at_distance(compiled, weights, origin):
    initial, graph = compiled
    n = len(graph)
    if initial != "P":
        return (None,) * (n + 1)

    # Negated utilities make the desired utility and mask order lexicographic.
    best = {0: [(0, 0)]}
    for bit, edges in enumerate(graph):
        next_best = {}
        origin_bit = (origin >> bit) & 1
        for src, dst, chosen, local in edges:
            if local != "P" or src not in best:
                continue
            if dst not in next_best:
                next_best[dst] = [None] * (bit + 2)
            target = next_best[dst]
            distance_change = chosen ^ origin_bit
            cost = -weights[bit] * chosen
            mask_bit = chosen << bit
            for distance, entry in enumerate(best[src]):
                if entry is None:
                    continue
                new_distance = distance + distance_change
                candidate = (entry[0] + cost, entry[1] | mask_bit)
                previous = target[new_distance]
                if previous is None or candidate < previous:
                    target[new_distance] = candidate
        best = next_best

    if 0 not in best:
        return (None,) * (n + 1)
    return tuple(None if entry is None else entry[1] for entry in best[0])


def moments(compiled, weights):
    initial, graph = compiled
    if initial != "P":
        return (0, 0)

    moments = {0: (1, 0, 0)}
    for bit, edges in enumerate(graph):
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in moments:
                continue
            count, total, squares = moments[src]
            previous_count, previous_total, previous_squares = following.get(
                dst, (0, 0, 0)
            )
            shift = chosen * weights[bit]
            following[dst] = (
                previous_count + count,
                previous_total + total + shift * count,
                previous_squares + squares + 2 * shift * total + shift * shift * count,
            )
        moments = following

    return moments.get(0, (0, 0, 0))[1:]
