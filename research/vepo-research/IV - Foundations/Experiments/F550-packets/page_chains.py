"""Pack immutable chain changes in fixed pages and inspect them in batches."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Layout:
    pages: tuple[tuple[tuple[int, str, int], ...], ...]
    middle: tuple[tuple[int, int], ...]
    initial: int
    limit: int


@dataclass(frozen=True)
class Receipt:
    acquired: tuple[int, ...]
    batches: int
    witness: tuple[int, int, int] | None
    cuts: tuple[int, ...] | None


def pack(lengths, capacity):
    """Minimize both storage and worst-case page reads. Positions start at zero."""
    if (type(lengths) is not tuple or not lengths
            or any(type(n) is not int or n < 1 for n in lengths)
            or type(capacity) is not int or capacity < 1):
        raise ValueError("positive chain lengths and page capacity required")

    b = capacity
    width = sum(2*n if n < b else n % b for n in lengths)
    front, tail, blocks, middle = [], [], [], []
    for h, n in enumerate(lengths):
        a = [(h, "A", i) for i in range(n)]
        z = [(h, "B", i) for i in range(n)]
        if n < b:
            front.extend(a + z)
            middle.append((0, 0))
            continue

        # Each part of the conditional fragment must fit a single page.
        r = n % b
        high = min(r, b - (width + len(tail)) % b)
        lo, hi = r - high, n - high
        middle.append((lo, hi))
        front.extend(a[hi:] + z[:lo])
        tail.extend(z[hi:] + a[:lo])
        for side in (a, z):
            blocks.extend(tuple(side[i:i+b]) for i in range(lo, hi, b))

    edges = front + tail
    pages = [tuple(edges[i:i+b]) for i in range(0, len(edges), b)]
    limit = (sum(n + min(n, b) for n in lengths) + b - 1) // b
    return Layout(tuple(pages + blocks), tuple(middle), (width+b-1)//b, limit)


def inspect(lengths, capacity, fetch, *, budget):
    """Fetch a tuple of (page number, sites) records per batch. See PAGE_CHAINS.md."""
    layout = pack(lengths, capacity)
    if type(budget) is not int or budget < layout.limit:
        raise ValueError("insufficient page budget")

    page_of = {site: p for p, sites in enumerate(layout.pages) for site in sites}
    bought = {}
    bits = {}
    batches = 0
    high = [-1] * len(lengths)
    low = list(lengths)

    def buy(numbers):
        nonlocal batches
        todo = sorted(set(numbers).difference(bought))
        if not todo:
            return None
        if len(bought) + len(todo) > layout.limit:
            raise RuntimeError("page bound exceeded")
        batch = tuple((p, layout.pages[p]) for p in todo)
        batches += 1
        reply = fetch(batch)
        if (type(reply) is not dict or any(type(p) is not int for p in reply)
                or reply.keys() != set(todo)):
            raise ValueError("expected exactly the requested page numbers")
        witness = None
        for p, sites in batch:
            answer = reply[p]
            if (type(answer) is not tuple or len(answer) != len(sites)
                    or any(type(value) is not bool for value in answer)):
                raise ValueError("one boolean per site in page order required")
            bought[p] = None
            for site, value in zip(sites, answer):
                bits[site] = value
                if value:
                    h, side, i = site
                    if side == "A":
                        high[h] = max(high[h], i)
                    else:
                        low[h] = min(low[h], i)
                    if high[h] >= low[h]:
                        witness = h, high[h], low[h]
        return witness

    def chain(h):
        lo, hi = layout.middle[h]
        if lo == hi:
            return
        if high[h] >= hi:
            yield {page_of[h, "B", i] for i in range(lo, high[h]+1)}
            return
        if low[h] < lo:
            yield {page_of[h, "A", i] for i in range(low[h], hi)}
            return
        # Empty purchased ends make every conditional site irrelevant.
        for start in range(hi-capacity, lo-1, -capacity):
            yield {page_of[h, "A", start]}
            if high[h] >= lo:
                yield {page_of[h, "B", i] for i in range(lo, high[h]+1)}
                return

    witness = buy(range(layout.initial))
    active = [chain(h) for h in range(len(lengths))]
    while active and witness is None:
        requests = set()
        remaining = []
        for worker in active:
            pages = next(worker, None)
            if pages is not None:
                requests.update(pages)
                remaining.append(worker)
        active = remaining
        witness = buy(requests)
    if witness is not None:
        return Receipt(tuple(bought), batches, witness, None)

    cuts = []
    for h, n in enumerate(lengths):
        # All A at and above cut and all B below it must be observed zeros.
        cut = n
        while cut and bits.get((h, "A", cut-1)) is False:
            cut -= 1
        if any(bits.get((h, "B", i)) is not False for i in range(cut)):
            raise RuntimeError("incomplete equality cover")
        cuts.append(cut)
    return Receipt(tuple(bought), batches, None, tuple(cuts))
