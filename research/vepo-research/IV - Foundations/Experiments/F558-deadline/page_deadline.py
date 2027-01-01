"""Schedule independent chain checks on a compact page_chains layout."""

from dataclasses import dataclass

from page_chains import Receipt, pack


@dataclass(frozen=True)
class Bounds:
    storage: int
    unrestricted: int
    limit: int


def _peel(q, waves):
    return (q + 2*waves - 2) // (2*waves - 1)


def _price(lengths, b, waves, layout):
    if type(waves) is not int or waves < 1:
        raise ValueError("positive integer deadline required")
    storage = len(layout.pages)
    if waves == 1:
        return Bounds(storage, layout.limit, storage)
    total = layout.initial
    for n in lengths:
        q, tail = divmod(n, b)
        if q:
            total += q + _peel(q, waves - bool(tail))
    return Bounds(storage, layout.limit, min(storage, total))


def quote(lengths, capacity, waves):
    return _price(lengths, capacity, waves, pack(lengths, capacity))


def inspect(lengths, capacity, waves, fetch, *, budget):
    """Use the page_chains fetch and receipt formats, with a hard batch cap."""
    layout = pack(lengths, capacity)
    bounds = _price(lengths, capacity, waves, layout)
    if type(budget) is not int or budget < bounds.limit:
        raise ValueError("insufficient page budget")

    page = {site: p for p, row in enumerate(layout.pages) for site in row}
    values = {}
    bought = {}
    last_a = [-1] * len(lengths)
    first_b = list(lengths)

    def work(h, n):
        lo, hi = layout.middle[h]
        if lo == hi:
            return  # Short chains are present in the initial purchase.
        t = waves
        if lo or hi < n:
            yield ()  # Other chains can start while the pooled ends arrive.
            if last_a[h] >= hi:
                yield {page[h, "B", i] for i in range(lo, last_a[h]+1)}
                return
            if first_b[h] < lo:
                yield {page[h, "A", i] for i in range(first_b[h], hi)}
                return
            t -= 1

        # Compare extrema only against the live interval. Conditional pages
        # from another chain can expose an irrelevant low A or high B.
        step = capacity * _peel((hi-lo)//capacity, t)
        while hi-lo > step:
            width = min(step, capacity * ((hi-lo)//(2*capacity)))
            yield ({page[h, "A", i] for i in range(hi-width, hi, capacity)}
                   | {page[h, "B", i] for i in range(lo, lo+width, capacity)})
            if last_a[h] >= hi-width:
                yield {page[h, "B", i] for i in range(lo+width, last_a[h]+1, capacity)}
                return
            if first_b[h] < lo+width:
                yield {page[h, "A", i] for i in range(hi-width-1, first_b[h]-1,
                                                      -capacity)}
                return
            lo += width
            hi -= width
        yield {page[h, side, i] for side in "AB" for i in range(lo, hi, capacity)}

    if waves == 1:
        todo = set(range(bounds.storage))
        workers = []
    else:
        todo = set(range(layout.initial))
        workers = [work(h, n) for h, n in enumerate(lengths)]
    batches = 0
    while workers or todo:
        active = []
        for worker in workers:
            request = next(worker, None)
            if request is not None:
                todo.update(request)
                active.append(worker)
        workers = active
        todo.difference_update(bought)
        if not todo:
            continue
        if batches >= waves or len(bought) + len(todo) > bounds.limit:
            raise RuntimeError("deadline or read limit exceeded")
        batch = tuple((p, layout.pages[p]) for p in sorted(todo))
        batches += 1
        reply = fetch(batch)
        if (type(reply) is not dict or any(type(p) is not int for p in reply)
                or reply.keys() != todo):
            raise ValueError("wrong page numbers")
        witness = None
        for p, row in batch:
            data = reply[p]
            if (type(data) is not tuple or len(data) != len(row)
                    or any(type(v) is not bool for v in data)):
                raise ValueError("expected a boolean tuple per requested page")
            bought[p] = None
            for site, marked in zip(row, data):
                values[site] = marked
                if marked:
                    h, side, i = site
                    if side == "A":
                        last_a[h] = max(last_a[h], i)
                    else:
                        first_b[h] = min(first_b[h], i)
                    if last_a[h] >= first_b[h]:
                        witness = h, last_a[h], first_b[h]
        if witness is not None:
            return Receipt(tuple(bought), batches, witness, None)
        todo.clear()

    cuts = []
    for h, n in enumerate(lengths):
        # Unknown sites could be marked. Rule out a witness even then.
        cut = max((i+1 for i in range(n) if values.get((h, "A", i), True)),
                  default=0)
        if any(values.get((h, "B", i), True) for i in range(cut)):
            raise RuntimeError("incomplete cover")
        cuts.append(cut)
    return Receipt(tuple(bought), batches, None, tuple(cuts))
