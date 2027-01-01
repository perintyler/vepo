"""Build a subcube with a visible inverse for both input rank and repair choice."""

from collections import defaultdict

from attached_rules import TRUE
from migration_check import require
from repair_rules import holds, labels, scope, toggle


class VisibleCube:
    def __init__(self, policy, chunks):
        x = self.model = policy.model.copy()
        self.observations = obs = {j: q for j, (_, q, _) in enumerate(chunks)}
        masks = [m for _, m in policy.answers]
        changed = set().union(*masks)
        at = defaultdict(list)
        for r in policy.rows:
            if TRUE in r or any(-t in r for t in r):
                continue
            edge = frozenset(abs(t) for t in r if holds(x, t))
            require(edge)
            for t in edge:
                at[t].append(edge)
        eligible = defaultdict(list)
        for j, q in obs.items():
            variables = scope(q)
            if changed.intersection(variables) or any(-t in q for t in q):
                continue
            for i in variables:
                if all(holds(x, t) for t in q if abs(t) != i):
                    eligible[i].append((variables - {i}, j))

        # Retain a fixed true literal in every clause. A private occurrence
        # must read exactly its chosen variable and stay clear of all edits.
        free, frozen = set(), set()
        self.readers = []
        for i in sorted(x, key=lambda t: (len(at[t]), t)):
            policy.work.charge("cube", len(at[i]) + len(eligible[i]))
            if i in frozen or any(edge - {i} <= free for edge in at[i]):
                continue
            options = [(len(block - frozen), j, block) for block, j in eligible[i]
                       if block.isdisjoint(free)]
            if options:
                _, j, block = min(options)
                free.add(i)
                frozen.update(block)
                self.readers.append((i, j))
        self.size = 1 << len(free)
        self.anchor = labels(x, obs)
        self.affected = {j for j, q in obs.items() if changed.intersection(scope(q))}
        self.signatures = {}
        for k, m in enumerate(masks):
            y = toggle(x, m)
            signature = frozenset(labels(y, obs) & self.affected)
            for j in self.affected:
                q = obs[j]
                require(not free.intersection(scope(q)) or any(-t in q for t in q)
                        or any(abs(t) not in free and not holds(y, t) for t in q))
            require(signature not in self.signatures)
            self.signatures[signature] = k
        self.masks = masks

    def select(self, rank):
        require(type(rank) is int and 0 <= rank < self.size)
        return toggle(self.model, {i for k, (i, _) in enumerate(self.readers) if rank >> k & 1})

    def inverse(self, active):
        """Recover (input rank, answer index) from an output occurrence set."""
        j = self.signatures.get(frozenset(active & self.affected))
        require(j is not None)
        rank = sum(1 << k for k, (_, t) in enumerate(self.readers)
                   if (t in active) != (t in self.anchor))
        require(labels(toggle(self.select(rank), self.masks[j]), self.observations) == active)
        return rank, j
