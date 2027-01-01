"""Dense addresses for induced suborders of a finite dependency order."""

from atomic_groups import union
from products import bits


class Ideals:
    """A mask in this index names coordinates, not a candidate assignment."""

    def __init__(self, groups, work):
        self.a = groups
        self.work = work
        self.sizes = {0: 1}

    def down(self, x):
        return x | union(self.a.pred[b] for b in bits(x))

    def up(self, x):
        return x | union(self.a.succ[b] for b in bits(x))

    def size(self, mask):
        if mask in self.sizes:
            return self.sizes[mask]
        if mask < 0 or mask & ~self.a.universe:
            raise ValueError("unknown group in index")
        self.work.charge("ideals", 1, 1_000_000)
        self.work.charge("vertices", mask.bit_count())
        # Split components in the induced order, retaining indirect comparisons.
        todo = component = mask & -mask
        while todo:
            b = todo & -todo
            todo ^= b
            new = mask & (self.a.pred[b] | self.a.succ[b]) & ~component
            todo |= new
            component |= new
        if component != mask:
            count = self.size(component) * self.size(mask ^ component)
        else:
            b = max(bits(mask), key=lambda j: (mask & (self.a.pred[j] | self.a.succ[j])).bit_count())
            count = self.size(mask & ~self.up(b)) + self.size(mask & ~self.down(b))
        self.sizes[mask] = count
        return count

    def rank(self, mask, x):
        """Zero-based lexicographic rank, lowest group number first."""
        if x < 0 or x & ~mask or self.down(x) & mask != x:
            raise ValueError("invalid projected ideal")
        rank = 0
        while mask:
            b = mask & -mask
            zero = mask & ~self.up(b)
            if x & b:
                rank += self.size(zero)
                mask &= ~self.down(b)
            else:
                mask = zero
        return rank

    def select(self, mask, rank):
        if not 0 <= rank < self.size(mask):
            raise ValueError("rank outside the state space")
        x = 0
        while mask:
            b = mask & -mask
            zero = mask & ~self.up(b)
            count = self.size(zero)
            if rank < count:
                mask = zero
            else:
                rank -= count
                x |= mask & self.down(b)
                mask &= ~self.down(b)
        return x


def largest_residual(index, visible, fixed, catalog):
    """Maximize the induced ideal count over possible batches.

    visible[b] lists roots that can ever see b. fixed[b] lists those forcing
    its current value. Lower bounds on fixed give upper bounds on the count.
    """
    memo = {}

    def safe(want):
        index.work.charge("avoid", want.bit_count())
        return catalog & ~union(fixed[b] for b in bits(want))

    def search(want):
        if want not in memo:
            index.work.charge("conflicts", 1, 100_000)
            batch = safe(want)
            missing = next((b for b in bits(want) if not visible[b] & batch), 0)
            if missing:
                # Every feasible subset must omit at least one member of this core.
                core = want
                for b in bits(want ^ missing):
                    if not safe(core ^ b) & visible[missing]:
                        core ^= b
                result = max(search(want ^ b) for b in bits(core))
            else:
                result = index.size(want), want
            memo[want] = result
        return memo[want]

    value, selected = search(sum(b for b in visible if visible[b] & ~fixed[b]))
    return value, safe(selected)
