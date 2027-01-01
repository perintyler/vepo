"""Two-batch changed-site recovery from incrementally maintained summaries."""

from collections import deque


class Unavailable(ValueError):
    """The read budget, graph shape or responses do not permit this decoder."""


def _degree(width):
    if type(width) is not int or width < 4 or width % 2:
        raise ValueError("expected an even width of at least four")
    return width // 3


def _outside(width, degree, site):
    # An offset j connects left group i to right group (i+j) mod half.
    group, offset = divmod(site, degree)
    half = width // 2
    left = group if group < half else (group - half - offset) % half
    return left * degree + offset


def _report(count):
    return 0 if not count else 1 if count % 2 else 2


class ReadPlan:
    """Plan a second batch from first replies in group order.

    First codes are 0 for empty, 1 for odd and 2 for positive even.
    Supply the requested outside parities in the order of self.addresses.
    """

    def __init__(self, first):
        if type(first) is not tuple or any(type(v) is not int or v not in (0, 1, 2)
                                           for v in first):
            raise ValueError("expected a tuple of ternary group codes")
        width = len(first)
        degree = _degree(width)
        sites = {}
        for group, code in enumerate(first):
            if code:
                for site in range(group * degree, (group + 1) * degree):
                    address = _outside(width, degree, site)
                    sites.setdefault(address, []).append(site)
                    if len(sites) > width:
                        raise Unavailable("second batch exceeds the read budget")
        self.first = first
        self.addresses = tuple(sites)
        self._pairs = tuple(map(tuple, sites.values()))
        self._degree = degree

    def decode(self, replies):
        if (type(replies) is not tuple or len(replies) != len(self.addresses)
                or any(type(v) is not int or v not in (0, 1) for v in replies)):
            raise ValueError("expected one bit per requested address")

        # Keep group and outside vertex numbers in disjoint ranges.
        width = len(self.first)
        residual = [x % 2 for x in self.first] + list(replies)
        incident = [set() for _ in residual]
        for vertex, sites in enumerate(self._pairs, width):
            for site in sites:
                group = site // self._degree
                incident[group].add((vertex, site))
                incident[vertex].add((group, site))

        leaves = deque(i for i, edges in enumerate(incident) if len(edges) == 1)
        counts = [0] * width
        changes = []
        while leaves:
            v = leaves.popleft()
            if not incident[v]:
                continue
            neighbor, site = incident[v].pop()
            incident[neighbor].remove((v, site))
            if residual[v]:
                changes.append(site)
                counts[site // self._degree] += 1
                residual[neighbor] ^= 1
                residual[v] = 0
            if len(incident[neighbor]) == 1:
                leaves.append(neighbor)

        if any(incident):
            raise Unavailable("active groups contain a cycle")
        if any(residual) or tuple(map(_report, counts)) != self.first:
            raise Unavailable("group reports and outside parities disagree")
        return tuple(sorted(changes))


class EditIndex:
    """Transient index for a stable ordering of width * floor(width/3) sites.

    Start at an unchanged baseline. The caller owns the individual site states
    and must supply each real change of baseline status exactly once. Serialize
    writes and hold a stable snapshot over both read batches.
    """

    def __init__(self, width):
        self._degree = _degree(width)
        self.size = width * self._degree
        self._counts = [0] * width
        self._parities = bytearray(self.size // 2)

    def transition(self, site, *, now_changed):
        """Apply a known insertion into or removal from the changed-site set."""
        if type(site) is not int or not 0 <= site < self.size or type(now_changed) is not bool:
            raise ValueError("expected a site index and Boolean destination status")
        group = site // self._degree
        updated = self._counts[group] + (1 if now_changed else -1)
        if not 0 <= updated <= self._degree:
            raise ValueError("group count would be out of range")
        address = _outside(len(self._counts), self._degree, site)
        self._counts[group] = updated
        self._parities[address] ^= 1

    def first_batch(self):
        return tuple(map(_report, self._counts))

    def second_batch(self, plan):
        if type(plan) is not ReadPlan or len(plan.first) != len(self._counts):
            raise ValueError("plan does not match the index width")
        return tuple(self._parities[i] for i in plan.addresses)

    def recover(self):
        """Return the sorted changed sites or raise Unavailable."""
        plan = ReadPlan(self.first_batch())
        return plan.decode(self.second_batch(plan))
