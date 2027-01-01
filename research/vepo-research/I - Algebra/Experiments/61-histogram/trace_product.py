"""Recover ordered word products from exact counts and one length profile."""

from collections import Counter


def histogram(words):
    """Aggregate multiplicities by token length."""
    result = Counter()
    for word, count in words.items():
        result[len(word)] += count
    return result


def _quotient(words, profile, reverse, limit, mass, work):
    """Trim q tokens, then invert a triangular sum of shorter prefixes."""
    q = max(profile)
    if q > max(map(len, words)):
        return None
    edges = [{}]
    parent = [-1]
    token = [None]
    depth = [0]
    residual = [0]
    paths = []
    for word, count in words.items():
        path = [0]
        i = 0
        for x in reversed(word) if reverse else word:
            if x not in edges[i]:
                edges[i][x] = len(edges)
                parent.append(i)
                token.append(x)
                depth.append(depth[i] + 1)
                residual.append(0)
                edges.append({})
            i = edges[i][x]
            path.append(i)
        if len(word) >= q:
            residual[path[len(word) - q]] += count
        paths.append(path)
    work['nodes'] += len(edges)
    values = [0] * len(edges)
    result = Counter()
    # Every child was inserted after its parent.
    for i in reversed(range(len(edges))):
        if residual[i] == 0:
            continue
        v, rem = divmod(residual[i], profile[q])
        if rem or v <= 0 or v > mass:
            return None
        limit -= depth[i] + 1
        if limit < 0:
            return None
        values[i] = v
        letters = []
        j = i
        while j:
            letters.append(token[j])
            j = parent[j]
            r = q - len(letters)
            if r >= 0:
                residual[j] -= v * profile.get(r, 0)
                if residual[j] < 0:
                    return None
        work['recovered_tokens'] += len(letters)
        result[tuple(letters if reverse else reversed(letters))] = v
    return result, paths, values


def factor_counts(outputs, right_lengths, *, work=None):
    """Find P, Q with outputs = P Q and histogram(Q) = right_lengths.

    Inputs are nonempty mappings with positive integer multiplicities.
    Words must be tuples of hashable tokens. The empty tuple is allowed.
    Returns a pair of Counters, or None when this profile is impossible.
    Multiple paths to an output contribute separately to its count.
    """
    if work is None:
        work = Counter()
    words = dict(outputs)
    profile = dict(right_lengths)
    if not words or any(type(w) is not tuple for w in words):
        raise ValueError('expected a nonempty mapping with tuple keys')
    if not profile or any(type(n) is not int or n < 0 for n in profile):
        raise ValueError('expected nonnegative lengths in a nonempty profile')
    if any(type(v) is not int or v <= 0 for row in (words, profile) for v in row.values()):
        raise ValueError('expected positive integer multiplicities')
    mass = sum(words.values())
    if mass % sum(profile.values()):
        return None
    limit = sum(len(w) + 1 for w in words)
    left = _quotient(words, profile, False, limit, mass, work)
    if left is None or not left[0]:
        return None
    p, starts, prefixes = left
    if sum(p.values()) * sum(profile.values()) != mass:
        return None
    right = _quotient(words, histogram(p), True, limit, mass, work)
    if right is None:
        return None
    q, ends, suffixes = right
    if dict(histogram(q)) != profile:
        return None
    # Count paths at every observed word. Equality of total mass above
    # rules out any additional output with positive multiplicity.
    for count, a, b in zip(words.values(), starts, ends):
        work['splits'] += len(a)
        if sum(prefixes[i] * suffixes[j] for i, j in zip(a, reversed(b))) != count:
            return None
    return p, q
