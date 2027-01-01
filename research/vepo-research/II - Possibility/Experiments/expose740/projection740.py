"""Index distinct visible repairs with minimum physical distance."""

from attached_rules import TRUE
from migration_check import require
from nearest_budget import restrict_optima
from nearest_reduce import graded_order, reduce_formula
from order_blocks import Work
from ordinal_diagram import Diagram, ONE, ZERO, scale
from repair_rules import labels, toggle, valid


class IndexWork(Work):
    def charge(self, key, n, limit=40000000):
        if key == "nodes":
            limit = 160000
        super().charge(key, n, limit)


class Memo(dict):
    def __setitem__(self, key, value):
        if len(self) >= 260000:
            raise OverflowError("nearest memo")
        super().__setitem__(key, value)


def compile_buckets(rows, seq, visible, work):
    pos = {i: j for j, i in enumerate(seq)}
    dd = Diagram(work)
    dd.memo = Memo()

    def neg(z):
        return dd.apply(False, ONE, scale(-1, z))

    def forget(left, right):
        # Both are Boolean until the hidden phase is complete.
        if left == ONE or right == ONE:
            return ONE
        if left == ZERO or left == right:
            return right
        if right == ZERO:
            return left
        return neg(dd.apply(True, neg(left), neg(right)))

    def product(factors):
        layer = sorted(factors)
        while len(layer) > 1:
            layer = [dd.apply(True, layer[j], layer[j+1]) if j+1 < len(layer) else layer[j]
                     for j in range(0, len(layer), 2)]
        return layer[0] if layer else ONE

    pool = [[] for _ in seq]
    for c in sorted(map(sorted, rows)):
        require(c)
        z = ZERO
        for x in sorted(c, key=lambda i: -pos[abs(i)]):
            k = pos[abs(x)]
            z = dd.mk(k, z, ONE) if x > 0 else dd.mk(k, ONE, z)
        pool[k].append(z)
    value = 1
    trace = []
    for k, i in enumerate(seq):
        work["step"] = k
        if i in visible and "projected" not in work:
            work["projected"] = work["nodes"]
        left, right = [product([dd.branch(z, k, side) for z in pool[k]]) for side in (0, 1)]
        trace.append((i, left, right))
        result = dd.apply(False, left, right) if i in visible else forget(left, right)
        if result==ZERO:return 0,[],[]
        if result[1]:
            j = dd.nodes[result[1]][0]
            require(j > k)
            pool[j].append(result)
        else:
            require(i in visible or result == ONE)
            value *= result[0]
            if value.bit_length() > 8192:
                raise OverflowError("nearest count")
    work["memo"] = len(dd.memo)
    return value, trace, dd.nodes



from repair_rules import scope,toggled,holds
from preference_cores import simplify_units
from live725 import memory
class Project:
    def __init__(self,rows,flags):
        self.work=w=IndexWork()
        self.n=0
        state=simplify_units(rows,w)
        if state is None:return
        fixed,tail=state
        self.fixed={abs(t):t>0 for t in fixed if abs(t) in flags}
        visible=flags-self.fixed.keys()
        var=visible|{abs(t) for row in tail for t in row}
        dense={i:j for j,i in enumerate(sorted(var),1)}
        simple={frozenset(dense[abs(t)]*(1 if t>0 else -1) for t in row) for row in tail}
        self.rev={dense[i]:i for i in visible}
        self.seq=graded_order(simple,set(self.rev),dense,w)
        self.n,self.trace,self.nodes=compile_buckets(simple,self.seq,self.rev,w)
    def accepts(self,high):
        if not self.n or any((i in high)!=v for i,v in self.fixed.items()):return False
        for i,l,r in reversed(self.trace):
            if i not in self.rev:break
            n,j=r if self.rev[i] in high else l
            while j:
                self.work.charge("walk",1)
                level,a,b=self.nodes[j]
                d,j=b if self.rev[self.seq[level]] in high else a
                n*=d
            if not n:return False
        return True

