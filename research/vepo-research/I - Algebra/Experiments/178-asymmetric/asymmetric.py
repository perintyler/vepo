"""Exact directed synchronization optimizer for two-bit recovery codes."""
from dataclasses import dataclass


# Entry i is the mask of types whose checks are required by a type i write.
GROUPS = (1, 2)
LEVELS = (1, 3, 7)
STATIC = (29, 46, 13, 14, 63, 63)


@dataclass(frozen=True)
class Design:
    cost: int
    template: tuple
    types: tuple
    transitions: int

    def rows(self):
        return tuple(sum(1 << j for j, t in enumerate(self.types) if self.template[s] >> t & 1)
                     for s in self.types)

    def masks(self):
        all_files = (1 << len(self.types))-1

        def group(types):
            return sum(1 << j for j, t in enumerate(self.types) if types >> t & 1)

        a, b = {GROUPS: (1, 2), LEVELS: (1, 3), STATIC: (13, 14)}[self.template]
        return (0, group(a), group(b), all_files)

    def report(self, writes):
        """Index into masks. Mergeable designs combine decoded masks by OR."""
        if writes < 0 or writes >> len(self.types):
            raise ValueError("unknown write")
        active = 0
        for i, t in enumerate(self.types):
            if writes >> i & 1:
                active |= 1 << t
        if self.template == GROUPS:
            return active
        if self.template == LEVELS:
            return active.bit_length()
        if not active:
            return 0
        if active & 48 or active & 3 == 3:
            return 3
        if active & 3:
            return active & 3
        return 1 if active & 4 else 2


def optimize(n, costs, mode="merge", budget=500_000):
    """Directed nonnegative costs (i,j,w), additive, omitted pairs free.
    Exact DP in input order retaining assigned vertices with future interactions.
    """
    templates = {"merge": (GROUPS, LEVELS), "groups": (GROUPS,), "static": (STATIC,)}
    if mode not in templates or n < 0:
        raise ValueError("unknown mode or negative size")
    last = list(range(n))
    incoming = [[] for _ in range(n)]
    for i, j, w in costs:
        if not (0 <= i < n and 0 <= j < n and w >= 0):
            raise ValueError("bad cost")
        if w:
            last[min(i, j)] = max(last[min(i, j)], i, j)
            incoming[max(i, j)].append((i, j, w))

    best = None
    transitions = 0
    for template in templates[mode]:
        dp = {(): (0, ())}
        live = []
        for v in range(n):
            live = [j for j in live+[v] if last[j] > v]
            after = {}
            for cost, prefix in dp.values():
                for t in range(len(template)):
                    transitions += 1
                    if transitions > budget:
                        raise OverflowError("assignment budget")
                    p = prefix+(t,)
                    score = cost+sum(w for i, j, w in incoming[v] if template[p[i]] >> p[j] & 1)
                    key = tuple(p[j] for j in live)
                    if key not in after or after[key][0] > score:
                        after[key] = score, p
            dp = after
        value, assignment = dp[()]
        if best is None or value < best[0]:
            best = value, template, assignment
    return Design(*best, transitions)
