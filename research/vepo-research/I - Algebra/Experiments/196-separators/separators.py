"""Exact Cartesian choice for independent progress workers."""
from broadcast import _check, _count, _window
from prefixes import Prefixes, volume
from progress import _bits


def components(down, public):
    """Undirected Hasse components with public vertices removed."""
    if public < 0 or public >> len(down):
        raise ValueError("unknown public vertex")
    graph = [0]*len(down)
    for i, x in enumerate(down):
        if public >> i & 1:
            continue
        proper = x ^ (1 << i)
        covers = proper & ~public
        for j in _bits(proper):
            covers &= ~(down[j] ^ (1 << j))
        graph[i] |= covers
        for j in _bits(covers):
            graph[j] |= 1 << i
    todo = ((1 << len(down))-1) ^ public
    parts = []
    while todo:
        fresh = todo & -todo
        block = 0
        while fresh:
            v = fresh & -fresh
            fresh ^= v
            block |= v
            fresh |= graph[v.bit_length()-1] & ~block
        todo ^= block
        parts.append(block)
    return tuple(parts)


def choose(down, chain, masks, cap=256, minimum=1, budget=1000000):
    """Minimize padded volume subject to Cartesian choice in every fiber."""
    a = _check(down, chain, cap)
    l, r = masks
    if l & r or (l | r) & a or l | r | a != (1 << len(down))-1:
        raise ValueError("expected disjoint cover")
    if minimum <= 0 or minimum & (minimum-1):
        raise ValueError("expected power of two")
    count = _count(down)
    calls = 0
    paths = {0: (0, 0, (), l)}
    for i in range(len(chain)+1):
        size, n, keep, left = paths[i]
        for j in range(i+1, len(chain)+2):
            calls += 1
            if calls > budget:
                raise OverflowError("arc budget")
            _, free = _window(down, chain, i, j)
            skip = a & free
            options = []
            for u, v in ((free & l, free & ~l), (free & ~r, free & r)):
                x, y = count(u), count(v)
                if max(x, y) <= cap and x*y == count(free):
                    options.append((max(volume(x, y), minimum), u & skip))
            if not options:
                if j == i+1:
                    return None
                break
            charge, taken = min(options)
            dest = keep + ((chain[j-1],) if j <= len(chain) else ())
            candidate = size+charge, n+1, dest, left | taken
            if j not in paths or candidate < paths[j]:
                paths[j] = candidate
    size, n, keep, left = paths[len(chain)+1]
    right = ((1 << len(down))-1) ^ left ^ sum(1 << v for v in keep)
    return size, keep, (left, right), calls


class Independent(Prefixes):
    """Enforce Cartesian choice and a maximum public prefix length."""
    def __init__(self, down, chain, masks, width, shared, cap=256):
        if not 0 <= shared <= width:
            raise ValueError("bad prefix bound")
        super().__init__(down, chain, masks, cap)
        if any(block & masks[0] and block & masks[1]
               for block in components(down, self.codec.public)):
            raise ValueError("private dependency across workers")
        lengths = [min(shared, width-u-v) for u, v in self.widths]
        if min(lengths) < 0:
            raise ValueError("private fields overflow")
        self.width = width
        self.volume = 0
        self.tags = {}
        for i in sorted(range(len(lengths)), key=lengths.__getitem__):
            n = lengths[i]
            shift = width-n
            self.base[i] = self.volume
            self.tags[n, self.volume >> shift] = i
            self.volume += 1 << shift
        if self.volume > 1 << width:
            raise ValueError("prefix budget exceeded")
