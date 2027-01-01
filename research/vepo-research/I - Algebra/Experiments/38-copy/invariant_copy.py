"""Byte-optimal ADD and absolute-end COPY across a family of source words."""
from collections import deque
from itertools import chain


def number(x):
    if not 0 <= x < 1 << 63:
        raise ValueError("out of range")
    data = bytearray()
    while x >= 128:
        data.append(128 | (x & 127))
        x >>= 7
    data.append(x)
    return data


def consensus(bases, target):
    """Column agreement, including decoded bytes at base-dependent positions."""
    n = min(map(len, bases))
    if len(bases) == 1:
        return n, chain(bases[0], target)
    cols = zip(*(chain(s, target) for s in bases))
    return n, (c[0] if c.count(c[0]) == len(c) else 256 for c in cols)


class Index:
    """Suffix automaton. 'end' stores the earliest exclusive occurrence end."""

    def __init__(self, data):
        links, size, arcs, end = [-1], [0], [{}], [0]
        last = 0
        for j, ch in enumerate(data, 1):
            p, last = last, len(links)
            links.append(0)
            size.append(j)
            arcs.append({})
            end.append(j)
            while p >= 0 and ch not in arcs[p]:
                arcs[p][ch] = last
                p = links[p]
            if p < 0:
                continue
            q = arcs[p][ch]
            if size[p] + 1 == size[q]:
                links[last] = q
                continue
            clone = len(links)
            links.append(links[q])
            size.append(size[p] + 1)
            arcs.append(arcs[q].copy())
            end.append(end[q])
            links[last] = links[q] = clone
            while p >= 0 and arcs[p].get(ch) == q:
                arcs[p][ch] = clone
                p = links[p]
        self.links, self.size, self.arcs, self.end = links, size, arcs, end

    def matches(self, target, n, limit):
        state = length = 0
        for i, ch in enumerate(target):
            latest = min(n + i, limit)
            while True:
                dest = self.arcs[state].get(ch)
                if dest is not None and self.end[dest] <= latest:
                    state, length = dest, length + 1
                    break
                if not state:
                    break
                state = self.links[state]
                length = self.size[state]
            yield length, self.end[state]


def pack(bases, target, stats=None):
    """Return the minimum-size instruction stream. Inputs are byte strings."""
    n, columns = consensus(bases, target)
    if not target:
        return b''
    index = Index(columns)
    limits = [(1 << (7 * k)) - 1 for k in range(1, len(number(n + len(target))) + 1)]
    scans = [index.matches(target, n, limit) for limit in limits]
    bands = [(lo, hi, deque()) for lo, hi in zip([1]+[v+1 for v in limits], limits)
             if lo <= len(target)]
    cost = [0]
    prev = [None]
    candidates = 0
    for t in range(1, len(target)+1):
        # Every ADD in one width band has the same overhead.
        best = (t + 20, 0, 0)
        for width, (lo, hi, queue) in enumerate(bands, 1):
            k = t - lo
            if k < 0:
                break
            while queue and queue[0] < t - hi:
                queue.popleft()
            while queue and cost[k]-k <= cost[queue[-1]]-queue[-1]:
                queue.pop()
            queue.append(k)
            k = queue[0]
            best = min(best, (cost[k]+1+width+t-k, k, 0))
            candidates += 1

        # Merge the increasing breakpoints of end price and length price.
        covered = tier = 0
        for price, scan in enumerate(scans, 1):
            length, end = next(scan)
            while covered < length:
                upto = min(length, limits[tier])
                k = t - upto
                best = min(best, (cost[k]+2+tier+price, k, end))
                candidates += 1
                covered = upto
                if covered == limits[tier]:
                    tier += 1
        cost.append(best[0])
        prev.append(best[1:])

    parts = []
    t = len(target)
    while t:
        k, end = prev[t]
        part = bytearray([int(bool(end))])
        part.extend(number(t-k))
        part.extend(number(end) if end else target[k:t])
        parts.append(part)
        t = k
    result = b''.join(reversed(parts))
    assert len(result) == cost[-1]
    if stats is not None:
        stats.update(dict(states=len(index.links), priced=candidates,
                          instructions=len(parts), copies=sum(x[0] for x in parts)))
    return result


def unpack(base, frame, size):
    """A caller-provided exact output size bounds expansion."""
    if not 0 <= size < 1 << 63:
        raise ValueError("invalid output size")
    out = bytearray(base)
    pos = 0

    def read():
        nonlocal pos
        value = 0
        for shift in range(0, 63, 7):
            if pos == len(frame):
                raise ValueError("truncated integer")
            x = frame[pos]
            pos += 1
            value |= (x & 127) << shift
            if x < 128:
                if shift and not x:
                    raise ValueError("overlong integer")
                return value
        raise ValueError("oversized integer")

    while pos < len(frame):
        code = frame[pos]
        pos += 1
        length = read()
        if not 0 < length <= len(base) + size - len(out):
            raise ValueError("invalid instruction length")
        if code == 0:
            if len(frame)-pos < length:
                raise ValueError("truncated ADD")
            out.extend(frame[pos:pos+length])
            pos += length
        elif code == 1:
            end = read()
            if not length <= end < len(out) + length:
                raise ValueError("invalid COPY range")
            for i in range(end-length, end):
                out.append(out[i])
        else:
            raise ValueError("invalid opcode")
    if len(out) != len(base) + size:
        raise ValueError("wrong output size")
    return bytes(out[len(base):])
