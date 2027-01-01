"""Choose guaranteed distinct leaf probes for a single masked menu language."""
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Probe:
    choices: tuple[int, ...]
    text: bytes


def _few(sites, masks, limit):
    """Keep up to limit distinct texts with one occurrence witness per text."""
    later = {len(masks): {b"": ()}}
    for menu in reversed(sites):
        here = {}
        for j, word in enumerate(menu):
            for end, suffixes in later.items():
                start = end - len(word)
                if start < 0 or any(b not in masks[start + i] for i, b in enumerate(word)):
                    continue
                keep = here.setdefault(start, {})
                for suffix, choices in suffixes.items():
                    if len(keep) == limit:
                        break
                    keep.setdefault(word + suffix, (j,) + choices)
        later = here
    return later.get(0, {})


def _regular(sites, masks):
    """If possible, cover every allowed symbol by two paths, one byte at a time."""
    def steps(state):
        i, rest = state
        if rest:
            yield rest[0], (i, rest[1:]), ()
            return
        skipped = ()
        while i < len(sites):
            menu = sites[i]
            for j, word in enumerate(menu):
                if word:
                    yield word[0], (i + 1, word[1:]), skipped + (j,)
            if b"" not in menu:
                return
            skipped += (menu.index(b""),)
            i += 1

    def finish(state):
        i, rest = state
        if rest or any(b"" not in menu for menu in sites[i:]):
            return None
        return tuple(menu.index(b"") for menu in sites[i:])

    first = (0, b"")
    layer = {(first, first, False): ((), ())}
    for allowed in masks:
        nxt = {}
        for (left, right, diff), (u, v) in layer.items():
            for x, a, p in steps(left):
                for y, b, q in steps(right):
                    if {x, y} == allowed:
                        nxt.setdefault((a, b, diff or x != y), (u + p, v + q))
        layer = nxt
    for (left, right, diff), (u, v) in layer.items():
        a, b = finish(left), finish(right)
        if diff and a is not None and b is not None:
            return u + a, v + b
    return None


def safe_pair(sites, length, k, *, masks=None):
    """Return two Probe witnesses or None. See SAFE_PAIR.md for the oracle contract."""
    sites = tuple(tuple(menu) for menu in sites)
    if (type(length) is not int or length < 0 or type(k) is not int or k < 1
            or any(not menu or any(not isinstance(w, bytes) for w in menu)
                   for menu in sites)):
        raise ValueError("expected byte menus, nonnegative length and positive k")
    if length > sum(max(map(len, menu)) for menu in sites):
        raise ValueError("infeasible length")
    alphabet = frozenset(b for menu in sites for word in menu for b in word)
    if masks is None:
        masks = (alphabet,) * length
    else:
        masks = tuple(frozenset(m) for m in masks)
        if len(masks) != length or any(type(b) is not int or not 0 <= b <= 255
                                       for m in masks for b in m):
            raise ValueError("each position needs an allowed set of byte values")
    sample = _few(sites, masks, k)
    if len(sample) < k:
        raise ValueError("fewer distinct texts than claimed leaves")
    if k == 1:
        return None

    rare = {}
    frequent = []
    for i, allowed in enumerate(masks):
        common = set()
        for b in sorted(allowed & alphabet):
            restricted = masks[:i] + (frozenset((b,)),) + masks[i + 1:]
            words = _few(sites, restricted, k - 1)
            if len(words) == k - 1:
                common.add(b)
            else:
                rare.update(words)
        if len(common) > 2:
            return None
        frequent.append(common)

    def works(x, y):
        if any(not common <= {a, b} for common, a, b in zip(frequent, x, y)):
            return False
        return sum(any(c != a and c != b for a, b, c in zip(x, y, z))
                   for z in rare) <= k - 2

    if len(rare) <= k - 2:
        choices = _regular(sites, frequent)
        if choices is not None:
            return tuple(Probe(js, b"".join(menu[j] for menu, j in zip(sites, js)))
                         for js in choices)

    for x, u in rare.items():
        need = [common - {b} for common, b in zip(frequent, x)]
        if any(len(m) > 1 for m in need):
            continue
        restricted = [m or common for m, common in zip(need, frequent)]
        for y, v in _few(sites, restricted, 1).items():
            if works(x, y):
                return Probe(u, x), Probe(v, y)
    for x, y in combinations(rare, 2):
        if works(x, y):
            return Probe(rare[x], x), Probe(rare[y], y)
    return None
