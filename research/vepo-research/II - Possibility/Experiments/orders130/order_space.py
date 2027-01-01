"""Index a superset of peak-optimal orders and sample by exact rejection."""

from bisect import bisect_right
from math import comb, factorial

from migration_check import require, verify
from migration_order import Budget, Scheduler
from products import bits


def transition(scheduler, plan, last):
    """Force memberships at a tight cut using the verified packing."""
    mandatory = plan["core"] ^ last
    pairs = plan["pairs"].get(str(last.bit_length()), [])
    rows = list(zip(scheduler.old, scheduler.new))
    scheduler.charge("boundary", len(rows))
    used = {i for i, (a, b) in enumerate(rows) if a & mandatory and b & last}
    if len(used) + len(pairs) > plan["upper"]:
        return None
    require(len(used) + len(pairs) == plan["upper"])
    successors = {i: i for i in bits(scheduler.universe)}

    def imply(source, target):
        scheduler.charge("implications", source.bit_count())
        for i in bits(source):
            successors[i] |= target

    for i, j in pairs:
        bridge = rows[i][1] & rows[j][0] & ~plan["core"]
        z = bridge & -bridge
        imply(rows[j][0], z)
        imply(z, rows[i][1])
        used.update((i, j))
    for i, (a, b) in enumerate(rows):
        if i not in used:
            imply(a, b)

    # Keep only forced literals. Other implications are checked by rejection.
    scheduler.charge("closure", len(successors)**2)
    for i in successors:
        for j in successors:
            if i & successors[j]:
                successors[j] |= successors[i]
    blocked = sum(i for i, row in successors.items() if row & last)
    for j in bits(mandatory):
        mandatory |= successors[j]
    if mandatory & blocked:
        return None
    return mandatory, scheduler.universe ^ blocked


class Side:
    """Count orders up to a given subset. Use all orders on large sides."""

    def __init__(self, scheduler, peak, domain, reverse, threshold):
        self.dp = None
        n = domain.bit_count()
        if n > threshold:
            return
        self.items = list(bits(domain))
        self.pos = {x: 1 << j for j, x in enumerate(self.items)}
        self.domain = domain
        size = 1 << n
        start, end = scheduler.start, scheduler.finish
        if reverse:
            start, end = end, start
        scheduler.charge("projection", (len(start)+len(end))*(n+1))
        scheduler.charge("zeta", n*size)
        scheduler.charge("table", size+n*size//2)
        zero, one = [0]*size, [0]*size
        for m, v in start.items():
            zero[self.index(m)] += v
        for m, v in end.items():
            if not m & ~domain:
                one[self.index(m)] += v
        for b in bits(size-1):
            for i in range(size):
                if i & b:
                    zero[i] += zero[i ^ b]
                    one[i] += one[i ^ b]
        dp = [1]+[0]*(size-1)
        for i in range(1, size):
            if zero[(size-1) ^ i]+one[i] >= scheduler.varying-peak:
                dp[i] = sum(dp[i ^ b] for b in bits(i))
        self.dp = dp

    def index(self, mask):
        return sum(self.pos[j] for j in bits(mask & self.domain))

    def count(self, mask):
        if self.dp is None:
            return factorial(mask.bit_count())
        return self.dp[self.index(mask)]

    def decode(self, mask, rank):
        # Partition by the last item on the way from the empty side.
        order = []
        while mask:
            for b in bits(mask):
                weight = self.count(mask ^ b)
                if rank < weight:
                    order.append(b)
                    mask ^= b
                    break
                rank -= weight
            else:
                raise ValueError("side rank")
        return order[::-1]


def choose(mask, k, rank):
    """Unrank k-element subsets by successive include/exclude choices."""
    subset = 0
    for b in bits(mask):
        if not k:
            break
        mask ^= b
        weight = comb(mask.bit_count(), k-1)
        if rank < weight:
            subset |= b
            k -= 1
        else:
            rank -= weight
    return subset


class OrderSpace:
    def __init__(self, paths, old, new, plan, threshold=17):
        require(0 <= threshold <= 17 and len(paths) <= 512)
        self.work = Budget()
        self.s = Scheduler(list(paths), old, new, self.work)
        verify(paths, old, new, plan, self.work.charge)
        self.peak = plan["upper"]
        require(plan["lower"] == self.peak)
        self.ends = []
        self.blocks = []
        self.size = 0
        if not plan["core"]:
            # Certified peak zero. Every prefix will still be checked.
            side = Side(self.s, self.peak, self.s.universe, False, threshold)
            empty = Side(self.s, self.peak, 0, True, threshold)
            self.add(side.count(self.s.universe), 0, side, empty, self.s.universe, 0, 0)
        for last in bits(plan["core"]):
            interval = transition(self.s, plan, last)
            if interval is None:
                continue
            lo, hi = interval
            free = hi ^ lo
            rest = self.s.universe ^ last
            left = Side(self.s, self.peak, hi, False, threshold)
            right = Side(self.s, self.peak, rest ^ lo, True, threshold)
            if left.dp is None and right.dp is None:
                for k in range(free.bit_count()+1):
                    weight = (comb(free.bit_count(), k)*factorial(lo.bit_count()+k)
                              * factorial(rest.bit_count()-lo.bit_count()-k))
                    self.add(weight, last, left, right, lo, free, k)
            else:
                self.work.charge("subsets", (1 << free.bit_count())*(2*threshold+1))
                sub = free
                while True:
                    x = lo | sub
                    self.add(left.count(x)*right.count(rest ^ x), last, left, right, x, 0, 0)
                    if not sub:
                        break
                    sub = (sub-1) & free
        require(self.size > 0)

    def add(self, weight, *block):
        if weight:
            if len(self.blocks) >= 200_000:
                raise OverflowError("order blocks")
            self.size += weight
            self.ends.append(self.size)
            self.blocks.append(block)

    def decode(self, rank):
        """Return a proposal as an ordered list of single-bit masks."""
        if not 0 <= rank < self.size:
            raise IndexError("proposal rank")
        index = bisect_right(self.ends, rank)
        last, left, right, lo, free, k = self.blocks[index]
        if index:
            rank -= self.ends[index-1]
        rank, subset = divmod(rank, comb(free.bit_count(), k))
        x = lo | choose(free, k, subset)
        y = self.s.universe ^ x ^ last
        a, b = divmod(rank, right.count(y))
        return left.decode(x, a)+([last] if last else [])+right.decode(y, b)[::-1]

    def accept(self, order):
        """Check all prefixes in one pass over endpoint supports."""
        position = {b: i for i, b in enumerate(order, 1)}
        delta = [0]*(len(order)+1)
        for mask, v in self.s.start.items():
            delta[min(position[b] for b in bits(mask))] += v
        for mask, v in self.s.finish.items():
            delta[max(position[b] for b in bits(mask))] -= v
        cost = 0
        for v in delta:
            cost += v
            if cost > self.peak:
                return False
        return True

    def sample(self, rng, trials=64):
        for attempt in range(1, trials+1):
            rank = rng.randrange(self.size)
            proposal = self.decode(rank)
            if self.accept(proposal):
                return rank, [self.s.paths[b.bit_length()-1] for b in proposal], attempt
        raise OverflowError("no accepted proposal within trial limit")
