"""Derive the finest atomic file batches from the whole-file lexical rule."""

from line_edits import compile_family
from migration_check import require
from products import bits


def union(rows):
    value = 0
    for row in rows:
        value |= row
    return value


def implications(clauses):
    """Resolve paired positive and negative caller guards."""
    rules = set(map(frozenset, clauses))
    binary = set()
    for clause in rules:
        if len(clause) == 2:
            binary.add(tuple(sorted(clause)))
            continue
        require(len(clause) == 3)
        for literal in sorted(clause):
            rest = clause - {literal}
            if rest | {-literal} in rules:
                binary.add(tuple(sorted(rest)))
                break
        else:
            raise ValueError("expected whole-file caller guards")
    return sorted(binary)


class Groups:
    def __init__(self, paths, clauses):
        if len(paths) > 256:
            raise OverflowError("atomic file limit")
        self.paths = paths
        self.clauses = clauses
        self.rules = implications(clauses)
        required = {1 << i: 1 << i for i in range(len(paths))}
        for a, b in self.rules:
            require(a < 0 < b)
            required[1 << (-a-1)] |= 1 << (b-1)
        for j in required:
            for i in required:
                if j & required[i]:
                    required[i] |= required[j]
        # Equal reflexive closures are precisely the strongly connected files.
        blocks = {}
        for j, mask in required.items():
            blocks[mask] = blocks.get(mask, 0) | j
        self.units = sorted(blocks.values())
        self.ids = list(range(len(self.units)))
        self.universe = (1 << len(self.ids))-1
        self.pred = {}
        for i, block in enumerate(self.units):
            deps = required[block & -block] ^ block
            self.pred[1 << i] = self.project(deps)
        self.succ = {b: sum(j for j, row in self.pred.items() if row & b)
                     for b in self.pred}

    @classmethod
    def compile(cls, old, new):
        family = compile_family(old, new, whole_files=True)
        return cls([p for p, *_ in family.locations], family.clauses)

    def project(self, mask):
        return sum(1 << i for i, block in enumerate(self.units) if mask & block)

    def lift(self, old, new):
        a = [self.project(m) for m in old]
        b = [self.project(m) for m in new]
        up = [m | union(self.succ[i] for i in bits(m)) for m in a]
        down = [m | union(self.pred[i] for i in bits(m)) for m in b]
        return a, b, up, down

    def repair(self, order):
        """Move missing prerequisites forward without adding any lifted miss."""
        require(all(type(i) is int for i in order) and sorted(order) == self.ids)
        result = list(order)
        for _ in range(1 + len(order)*(len(order)-1)//2):
            seen = 0
            for i, item in enumerate(result):
                b = 1 << item
                missing = self.pred[b] & ~seen
                if missing:
                    j = result.index((missing & -missing).bit_length()-1)
                    result[i], result[j] = result[j], result[i]
                    break
                seen |= b
            else:
                return result
        raise ArithmeticError("precedence inversion count")

    def realize(self, order, old, new, expected):
        """Check the original lexical clauses and file-mask curve directly."""
        require(order == self.repair(order))
        require(len(expected) == len(order)+1 and expected[0] == 0)
        mask = 0
        batches = []
        for step, i in enumerate(order, 1):
            block = self.units[i]
            batches.append([self.paths[j.bit_length()-1] for j in bits(block)])
            mask |= block
            for clause in self.clauses:
                require(any(bool(mask & (1 << (abs(j)-1))) == (j > 0) for j in clause))
            cost = sum(bool(a & mask and b & ~mask) for a, b in zip(old, new, strict=True))
            require(cost == expected[step])
        return batches
