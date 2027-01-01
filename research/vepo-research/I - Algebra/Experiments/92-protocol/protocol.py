"""Optimal deterministic equality communication for public Boolean layouts."""

from dataclasses import dataclass

from consensus import Conflict, consensus, pullback
from flat import flat_suite
from orbit import alignments, partition


@dataclass(frozen=True)
class Schedule:
    sizes: tuple
    classes: int | None
    hub: object = None
    quotient: object = None

    def message(self, party, data):
        """Local operation. None is a rejection. Otherwise return the shared array."""
        if len(data) != self.sizes[party]:
            raise ValueError('unexpected filling size')
        if self.classes is None:
            return None
        if self.hub is not None:
            return pullback(self.hub.maps[party], data)
        start = sum(self.sizes[:party])
        values = [None] * self.classes
        seen = bytearray(self.classes)
        for j, v in enumerate(data):
            i = self.quotient.label(start + j)
            if seen[i] and values[i] != v:
                return None
            values[i] = v
            seen[i] = 1
        assert all(seen)
        return tuple(values)

    def widths(self, bits=8):
        """Fixed message widths for alphabets of size 2**bits."""
        if type(bits) is not int or bits < 1:
            raise ValueError('expected positive symbol width')
        c = self.classes
        return tuple(0 if c is None else bits * c + int(n > c) for n in self.sizes)

    def decide(self, wire, *, board=False):
        """Read the public transcript. Assumes honest local encoders."""
        widths = self.widths()
        first = min(range(len(widths)), key=widths.__getitem__)
        rest = [j for j in range(len(widths)) if j != first]
        count = 0 if not self.classes else (
            widths[first] + len(rest) if board else sum(widths))
        word = int.from_bytes(wire)
        if len(wire) != (count + 7) // 8 or word.bit_length() > count:
            raise ValueError('malformed transcript')
        if not self.classes:
            return self.classes == 0
        count -= widths[first]
        ref = word >> count
        if ref.bit_length() > 8 * self.classes:
            return False
        for j in rest:
            w = 1 if board else widths[j]
            count -= w
            value = (word >> count) & ((1 << w) - 1)
            if value != (1 if board else ref):
                return False
        return True

    def emit(self, inputs, *, board=False):
        """Simulate packed transmissions for byte contents. Return verdict, bits, bytes."""
        if len(inputs) != len(self.sizes):
            raise ValueError('unexpected party count')
        if any(not isinstance(data, bytes) or len(data) != n
               for data, n in zip(inputs, self.sizes)):
            raise ValueError("expected byte strings of public lengths")
        widths = self.widths()
        if self.classes is None or not self.classes:
            return self.classes == 0, 0, b''

        def code(i):
            msg = self.message(i, inputs[i])
            return 1 << (8 * self.classes) if msg is None else int.from_bytes(bytes(msg))

        first = min(range(len(inputs)), key=widths.__getitem__)
        reference = code(first)
        valid = reference.bit_length() <= 8 * self.classes
        ok = valid
        out, bits = reference, widths[first]
        for i in range(len(inputs)):
            if i == first:
                continue
            v = code(i)
            same = v == reference and valid
            ok = ok and same
            w = 1 if board else widths[i]
            out = (out << w) | (int(same) if board else v)
            bits += w
        return ok, bits, out.to_bytes((bits + 7) // 8)


def protocol(plans, *, force_orbits=False, max_shift=8192, work=None):
    """Public setup. Exact construction, fails closed on planning overflow."""
    plans = tuple(tuple(map(tuple, p)) for p in plans)
    if len(plans) < 2:
        raise ValueError('need two or more participants')
    sizes = tuple(sum(sum(g if len(g) == 1 else g[1:]) for g in p) for p in plans)
    if not force_orbits:
        hub = consensus(plans, work=work)
        if not isinstance(hub, Conflict):
            return Schedule(sizes, hub.maps[0].size, hub=hub)

    # Each star edge compares party zero to one other party.
    edges = []
    offset = 0
    for p, n in zip(plans[1:], sizes[1:]):
        tests = flat_suite(plans[0], p, max_shift=max_shift, work=work)
        _, rules = alignments(plans[0], p, tests.settings)
        for pairs in rules.values():
            if pairs is None:
                return Schedule(sizes, None)
            edges.extend((x, y + offset, d) for x, y, d in pairs)
        offset += n
    result = partition(sum(sizes), edges, work=work)
    return Schedule(sizes, result.classes, quotient=result)
