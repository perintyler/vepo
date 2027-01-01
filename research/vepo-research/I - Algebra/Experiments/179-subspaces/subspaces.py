"""Rank and merge recoverable progress as binary subspaces."""
from functools import lru_cache


def basis(vectors):
    """Unique reduced basis in increasing highest-pivot order."""
    rows = {}
    for v in vectors:
        if v < 0:
            raise ValueError("negative bit vector")
        for i, row in rows.items():
            if v >> i & 1:
                v ^= row
        if v:
            i = v.bit_length()-1
            for j in rows:
                if rows[j] >> i & 1:
                    rows[j] ^= v
            rows[i] = v
    return tuple(rows[i] for i in sorted(rows))


@lru_cache(None)
def count(d, k):
    if k < 0 or k > d:
        return 0
    if not k:
        return 1
    return count(d-1, k) + (count(d-1, k-1) << (d-k))


def size(d):
    if d < 0:
        raise ValueError("negative dimension")
    return sum(count(d, k) for k in range(d+1))


def _free(d, rows):
    pivots = {v.bit_length()-1 for v in rows}
    return [i for i in range(d-1) if i not in pivots]


def rank(d, vectors):
    rows = basis(vectors)
    if d < 0 or rows and rows[-1] >> d:
        raise ValueError("outside ambient dimension")

    def local(m, space):
        k = len(space)
        if not k:
            return 0
        if space[-1].bit_length() < m:
            return local(m-1, space)
        rest = space[:-1]
        digit = sum(((space[-1] >> j) & 1) << i for i, j in enumerate(_free(m, rest)))
        return count(m-1, k) + (local(m-1, rest) << (m-k)) + digit
    return sum(count(d, i) for i in range(len(rows))) + local(d, rows)


def unrank(d, tag):
    if not 0 <= tag < size(d):
        raise ValueError("unknown report")
    k = 0
    while tag >= count(d, k):
        tag -= count(d, k)
        k += 1

    def local(m, r, j):
        if not r:
            return ()
        skip = count(m-1, r)
        if j < skip:
            return local(m-1, r, j)
        index, digit = divmod(j-skip, 1 << (m-r))
        rows = local(m-1, r-1, index)
        tail = sum(((digit >> i) & 1) << t for i, t in enumerate(_free(m, rows)))
        return rows+((1 << (m-1)) | tail,)
    return local(d, k, tag)


def merge(d, a, b):
    return rank(d, unrank(d, a)+unrank(d, b))


def required(d, tag, files):
    """Mask of bypassable checks, with the same index order as files."""
    rows = unrank(d, tag)
    out = 0
    for i, x in enumerate(files):
        if x < 0 or x >> d or not x.bit_count() & 1:
            raise ValueError("file labels must be odd ambient vectors")
        if any((x & v).bit_count() & 1 for v in rows):
            out |= 1 << i
    return out


def section():
    """Ordered 256-point section followed by the complementary lifts in d=10."""
    points = [1 ^ w ^ (1023 if (w.bit_count()//2 + (w & 6).bit_count()) % 2 else 0)
              for w in range(0, 1024, 2) if w.bit_count() % 2 == 0]
    return tuple(points+[v ^ 1023 for v in points])
