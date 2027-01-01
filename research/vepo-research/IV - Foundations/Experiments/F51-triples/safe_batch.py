"""Maximum guaranteed distinct trace batch. See SAFE_BATCH.md."""
from itertools import combinations

from safe_pair import Probe, _few, safe_pair


def capacity(texts, leaves):
    """Sharp extremum over languages with the stated sizes and unrestricted length."""
    if type(texts) is not int or type(leaves) is not int or not 1 <= leaves <= texts:
        raise ValueError("expected positive integer counts with leaves <= texts")
    if leaves == 1:
        return 1
    required = texts - leaves + 2
    return 2 + (leaves - 2) // (required // 2)


def maximum_batch(sites, length, k, *, masks=None):
    """Largest batch always separated by the promised unknown unary-test tree."""
    sites = tuple(tuple(menu) for menu in sites)
    if masks is not None:
        masks = tuple(frozenset(m) for m in masks)
    seed = safe_pair(sites, length, k, masks=masks)
    if masks is None:
        alphabet = frozenset(b for menu in sites for w in menu for b in w)
        masks = (alphabet,) * length
    if seed is None:
        text, choices = next(iter(_few(sites, masks, 1).items()))
        return (Probe(choices, text),)
    if k == 2:
        return seed

    # A triple leaves all but at most one word outside some pair's box.
    limit = 3 * k - 4
    words = _few(sites, masks, limit)
    n = len(words)
    bound = capacity(n, k)
    if bound == 2:
        return seed
    items = tuple(Probe(js, w) for w, js in words.items())
    if n == k:
        return items

    neighbors = [0] * n
    for i, j in combinations(range(n), 2):
        x, y = items[i].text, items[j].text
        misses = 0
        for z in words:
            if any(c != a and c != b for a, b, c in zip(x, y, z)):
                misses += 1
                if misses > k - 2:
                    break
        else:
            neighbors[i] |= 1 << j

    # Enumerate cliques in increasing vertex order. The pair already suffices
    # wherever a branch cannot improve the incumbent.
    best = seed
    pending = [((), (1 << n) - 1)]
    while pending:
        taken, candidates = pending.pop()
        if len(taken) > len(best):
            best = tuple(items[i] for i in taken)
            if len(best) == bound:
                break
        if len(taken) + candidates.bit_count() <= len(best):
            continue
        first = candidates & -candidates
        i = first.bit_length() - 1
        rest = candidates ^ first
        pending.append((taken, rest))
        pending.append((taken + (i,), rest & neighbors[i]))
    return best
