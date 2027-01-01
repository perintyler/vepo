"""Encode a small pending-task set as a guaranteed superset. See FEEDBACK.md."""
from itertools import combinations
from math import comb


def _bits(count):
    return (count-1).bit_length()


def _write(index, count):
    width = _bits(count)
    return format(index, f"0{width}b") if width else ""


def _rank(items):
    return sum(comb(x, j) for j, x in enumerate(items, 1))


def _unrank(n, k, index):
    items = set()
    for a in reversed(range(n)):
        if k and index >= comb(a, k):
            index -= comb(a, k)
            items.add(a)
            k -= 1
    return items


class Feedback:
    """Parameters and codebooks shared before dispatch. Use only trusted parameters."""

    def __init__(self, tasks, pending_cap, decoded_cap, block, *, max_work=100000,
                 charge=lambda count: None):
        if (any(type(v) is not int for v in (tasks, pending_cap, decoded_cap, block))
                or not 1 <= pending_cap <= decoded_cap <= tasks or block < 1
                or max_work is not None and (type(max_work) is not int or max_work < 0)):
            raise ValueError("invalid feedback parameters")
        self.h, self.k, self.block = tasks, pending_cap, block
        self.cell = max(1, decoded_cap // (block * pending_cap))
        self.n = (tasks+self.cell-1) // self.cell
        self.cap = decoded_cap // self.cell
        self.span = (block*self.n+self.k-1) // self.k
        self.max_work = max_work
        self.charge = charge
        self.books = {}

    def _book(self, n, k):
        cap = min(n, (self.cap*k)//self.k)
        if cap == n or not k:
            return (tuple(range(n)) if k else (),)
        if cap == k:
            return None
        if (n, k) in self.books:
            return self.books[n, k]
        # Worst-case number of subset comparisons in greedy construction.
        work = comb(n, k)**2 * comb(n, cap)
        if self.max_work is not None and work > self.max_work:
            return None
        self.charge(work)
        missing = set(combinations(range(n), k))
        rows = []
        while missing:
            best = set()
            for option in combinations(range(n), cap):
                members = set(option)
                covered = {x for x in missing if members.issuperset(x)}
                if len(covered) > len(best):
                    winner, best = option, covered
            rows.append(winner)
            missing -= best
        self.books[n, k] = tuple(rows)
        return self.books[n, k]

    def encode(self, pending):
        indices = set(pending)
        if len(indices) > self.k or any(type(j) is not int or not 0 <= j < self.h for j in indices):
            raise ValueError("invalid task IDs or pending cap exceeded")
        marked = {i//self.cell for i in indices}
        for i in range(self.n):
            if len(marked) == self.k:
                break
            marked.add(i)
        pieces = []
        start = 0
        local = []
        for i in range(self.n):
            if i in marked:
                local.append(i-start)
            if (i+1) % self.span and i+1 < self.n and len(local) < self.block:
                continue
            n, k = i+1-start, len(local)
            book = self._book(n, k)
            pieces.extend((_write(n-1, self.span), _write(k, self.block+1)))
            if book is None:
                pieces.append(_write(_rank(local), comb(n, k)))
            else:
                index = next(j for j, row in enumerate(book) if set(row).issuperset(local))
                pieces.append(_write(index, len(book)))
            start, local = i+1, []
        return "".join(pieces)

    def decode(self, bits):
        if not isinstance(bits, str) or not set(bits) <= {"0", "1"}:
            raise ValueError("expected a binary string")
        offset = 0

        def read(count):
            nonlocal offset
            end = offset + _bits(count)
            if end > len(bits):
                raise ValueError("truncated feedback")
            index = int(bits[offset:end] or "0", 2)
            offset = end
            if index >= count:
                raise ValueError("invalid index")
            return index

        start = seen = 0
        result = set()
        while start < self.n:
            n, k = read(self.span)+1, read(self.block+1)
            if n > self.n-start or n > self.span-start % self.span or k > n or k+seen > self.k:
                raise ValueError("invalid block")
            book = self._book(n, k)
            rows = (_unrank(n, k, read(comb(n, k))) if book is None
                    else book[read(len(book))])
            for row in rows:
                a = (start+row)*self.cell
                result.update(range(a, min(a+self.cell, self.h)))
            start += n
            seen += k
        if offset != len(bits) or seen != self.k:
            raise ValueError("trailing bits or inconsistent count")
        return result
