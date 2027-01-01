"""Byte-optimal flat plans for independent binary choices, with repeated reads."""

from collections import Counter, defaultdict, deque
from struct import Struct

_HEADER = Struct('>4sI')
_TEST = Struct('>IIII')
_MAGIC = b'RBN1'
_LIMIT = 1 << 32


def _validate(plan):
    for stage in plan:
        if len(stage) == 3:
            name, *words = stage
            if type(name) is not int or not 0 <= name < _LIMIT:
                raise ValueError('expected unsigned 32-bit name')
        elif len(stage) == 1:
            words = stage
        else:
            raise ValueError('expected literal or binary choice')
        if any(type(w) is not bytes for w in words):
            raise ValueError('expected byte strings')
        yield tuple(stage)


def encode(plan):
    """Store any linked plan. The enclosing blob supplies the final extent."""
    table, body = bytearray(), bytearray()
    fixed = 0
    for g in _validate(plan):
        if len(g) == 1:
            fixed += len(g[0])
            body.extend(g[0])
        else:
            name, a, b = g
            if max(fixed, len(a), len(b)) >= _LIMIT:
                raise OverflowError('extent too large')
            table.extend(_TEST.pack(name, fixed, len(a), len(b)))
            body.extend(a)
            body.extend(b)
            fixed = 0
        if _HEADER.size + len(table) + len(body) >= _LIMIT:
            raise OverflowError('blob too large')
    return _HEADER.pack(_MAGIC, len(table) // _TEST.size) + table + body


def decode(blob):
    """Yield the plan from a complete blob. Consume fully to validate extents."""
    if type(blob) is not bytes or not _HEADER.size <= len(blob) < _LIMIT:
        raise ValueError('bad blob size')
    magic, n = _HEADER.unpack_from(blob)
    pos = _HEADER.size + n * _TEST.size
    if magic != _MAGIC or pos > len(blob):
        raise ValueError('bad header')
    for i in range(n):
        name, fixed, x, y = _TEST.unpack_from(blob, _HEADER.size + i * _TEST.size)
        a = pos + fixed
        b = a + x
        end = b + y
        if end > len(blob):
            raise ValueError('bad extent')
        if fixed:
            yield (blob[pos:a],)
        yield name, blob[a:b], blob[b:end]
        pos = end
    if pos < len(blob):
        yield (blob[pos:],)


def render(blob, enabled):
    """Resolve a complete blob with named bits set by membership in enabled."""
    on = set(enabled)
    return b''.join(g[0] if len(g) == 1 else g[1 + (g[0] in on)] for g in decode(blob))


def _edges(a, b):
    n = min(len(a), len(b))
    start = stop = 0
    while start < n and a[start] == b[start]:
        start += 1
    while stop < n - start and a[-1 - stop] == b[-1 - stop]:
        stop += 1
    return a[:start], a[start:len(a) - stop], b[start:len(b) - stop], a[len(a) - stop:]


def _blocks(a, b, k, budget, work):
    # Equal k-windows each score one. Chain by extending the diagonal
    # or by starting a nonoverlapping run after a completed endpoint.
    if min(len(a), len(b)) < k:
        return (), budget
    positions = defaultdict(list)
    for j in range(len(b) - k + 1):
        positions[b[j:j + k]].append(j)
    hits = sum(len(positions.get(a[i:i + k], ())) for i in range(len(a) - k + 1))
    if hits > budget:
        raise OverflowError('matching window limit exceeded')
    work['matches'] += hits
    if not hits:
        return (), budget
    empty = (0, None)
    best = empty
    tree = [empty] * (len(b) + 2)
    pending = deque()
    prev = {}
    for i in range(len(a) - k + 1):
        if len(pending) == k:
            for j, state in pending.popleft().items():
                t = j + k + 1
                while t < len(tree):
                    if state[0] > tree[t][0]:
                        tree[t] = state
                    t += t & -t
                    work['visits'] += 1
        row = {}
        for j in positions.get(a[i:i + k], ()):
            score, link = prev.get(j - 1, empty)
            t = j + 1
            while t:
                if tree[t][0] > score:
                    score, link = tree[t]
                t -= t & -t
                work['visits'] += 1
            if link and link[3:] == (i + k - 1, j + k - 1):
                link, u, v, _, _ = link
            else:
                u, v = i, j
            state = score + 1, (link, u, v, i + k, j + k)
            row[j] = state
            if state[0] > best[0]:
                best = state
        pending.append(row)
        prev = row
    blocks = []
    score, link = best
    while link:
        link, u, v, x, y = link
        blocks.append((u, v, x, y))
    work['saved_inside'] += score
    return reversed(blocks), budget - hits


def compile_blob(plan, *, max_matches=200_000, work=None):
    """Minimize encoded bytes for a plan with distinct input decision names.

    All equivalent flat encodings compete, including interleaved rereads.
    The whole input encoding must fit below 2**32 bytes. max_matches
    bounds the summed number of matching 17-byte windows after peeling.
    """
    if type(max_matches) is not int or max_matches < 0:
        raise ValueError('invalid matching window limit')
    if work is None:
        work = Counter()
    seen = set()
    remaining = max_matches
    out = []
    size = _HEADER.size
    for g in _validate(plan):
        if len(g) == 1:
            size += len(g[0])
            out.append(g)
            continue
        name, x, y = g
        if name in seen:
            raise ValueError('expected independent choices')
        seen.add(name)
        size += _TEST.size + len(x) + len(y)
        prefix, a, b, suffix = _edges(x, y)
        out.append((prefix,))
        if a or b:
            blocks, remaining = _blocks(a, b, _TEST.size + 1, remaining, work)
            i = j = 0
            for u, v, i_next, j_next in blocks:
                out.append((name, a[i:u], b[j:v]))
                out.append((a[u:i_next],))
                i, j = i_next, j_next
            out.append((name, a[i:], b[j:]))
        out.append((suffix,))
    if size >= _LIMIT:
        raise OverflowError('input too large')
    return encode(out)
