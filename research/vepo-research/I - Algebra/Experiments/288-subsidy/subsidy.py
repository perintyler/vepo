"""Share validation budget between independent components."""
from bulk import Bulk
from cushion import compile_forest, verify


def designated(rows, extra=0):
    """Pairs of exact worst and best designated cost at that worst."""
    if type(extra) is not int or extra < 0:
        raise ValueError("bad extra budget")
    rows = tuple(rows)
    if any(type(w) is not int or type(e) is not int or not 1 <= e <= w for w, e in rows):
        raise ValueError("bad costs")
    if extra:
        return len(rows)
    return min((len(rows) - 1 + e for w, e in rows if e < w),
               default=sum(w for w, e in rows))


def waves(rows, extra=0):
    """Fewest designated batches for one probe per task, or None.

    Only the test e == 1 matters here. Other e entries can be upper bounds
    when it is separately known that the exact e is greater than one.
    """
    rows = tuple(rows)
    designated(rows, extra)
    free = [i for i, (_, e) in enumerate(rows) if e == 1]
    paid = sorted((i for i, (_, e) in enumerate(rows) if e > 1),
                  key=lambda i: rows[i][0])
    batches = []
    while free or paid:
        group = free + [paid.pop() for _ in range(min(extra, len(paid)))]
        if not group:
            return None
        batches.append(tuple(group))
        free = []
        extra += sum(rows[i][0] - 1 for i in group)
    return tuple(batches)


class Subsidy(Bulk):
    """Atomic fused transaction. Exposes the root-count batches separately."""
    def __init__(self, support, outputs):
        support = tuple(support)
        super().__init__(support, outputs)
        self.forest = compile_forest(support)
        for t in self.forest:
            if t.rule == 'unary' and t.worst != 3:
                raise ValueError("unknown one-probe price")
        self.rows = tuple((t.worst, t.empty) for t in self.forest)
        self.worst = sum(w for w, _ in self.rows)

    def validate(self, index, extra=0):
        batches = waves(self.rows, extra)
        if batches is None:
            raise ValueError("cannot certify one probe per component")
        pending = set(range(len(self.rows)))
        trace = []
        for group in batches:
            trace.append(group)
            positive = []
            for i in group:
                pending.remove(i)
                m = index.counts[self.forest[i].path]
                if index.check(m > 0):
                    if self.forest[i].rule == 'terminal':
                        # Charge the full batch before rejecting.
                        positive.append(None)
                    else:
                        positive.append((i, m))
            if None in positive:
                return False, tuple(trace)
            if positive:
                # Root counts for mixed components already paid for.
                for i, m in positive:
                    t = self.forest[i]
                    if t.rule == 'mixed':
                        if not _mixed(index, t, m):
                            return False, tuple(trace)
                    elif not verify(index, (t,)):
                        return False, tuple(trace)
                return verify(index, tuple(self.forest[i] for i in sorted(pending))), tuple(trace)
        return True, tuple(trace)

    def valid(self, index, *, adaptive=True):
        if not adaptive:
            return super().valid(index, adaptive=False)
        if waves(self.rows) is None:
            return verify(index, self.forest)
        return self.validate(index)[0]

def _mixed(index, node, count):
    """CUSHION mixed rule after the initial integer probe."""
    if count > 1:
        return verify(index, node.children)
    for child in node.children:
        if index.check(index.counts[child.path] > 0):
            return bool(child.children) and verify(index, (child,))
    return index.leaf(node.path) is None
