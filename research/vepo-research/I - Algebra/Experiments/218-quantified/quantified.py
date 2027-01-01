"""Two legal measured schedules encoding a second-level quantified decision."""
from checkplan import linearize
from fanout import Deadlines


class Quantified:
    """Can a choice of the first k bits leave a CNF with no satisfying extension?"""

    def __init__(self, clauses, k):
        cs = [tuple(c) for c in clauses]
        if k < 1 or any(0 in c or len(c) != len(set(map(abs, c))) for c in cs):
            raise ValueError("need k positive and no repeated variable within a clause")
        last = max([k]+[abs(i) for c in cs for i in c])
        pairs = [(i, i+last) for i in range(1, k+1)]
        for i, j in pairs:
            cs.extend([(i, j), (-i, -j)])
        u, v = last+k+1, last+k+2
        self.receiver = v+1
        self.teams = []
        self.down = []

        def add(team, *pred):
            i = len(self.down)
            x = 1 << i
            for p in pred:
                x |= self.down[p]
            self.teams.append(team)
            self.down.append(x)
            return i

        p = add(0)
        variable_jobs = []
        starts = {}
        aux = []
        for i, j in pairs:
            q = add(-i)
            tokens = []
            for a in (i, j):
                h, r, t = add(a, q), add(a), add(a, p, q)
                starts[a] = ((h, r, t), (r, h, t))
                variable_jobs.extend((h, r, t))
                tokens.append(t)
                add(self.receiver, r)
            aux.append((-i, q, tokens))

        for a in (u, v):
            t, r = add(a, p), add(a)
            orders = ((r, t), (t, r))
            starts[a] = orders if a == u else orders[::-1]
            variable_jobs.extend((t, r))
            add(self.receiver, r)

        rings = []
        for c in cs:
            literals = c+(u, -v)
            exits = [add(abs(lit), p) for lit in literals]
            for idx, lit in enumerate(literals):
                entry = add(abs(lit), exits[idx-1])
                rings.append((lit, entry, exits[idx]))
                variable_jobs.extend((entry, exits[idx]))
        markers = {a: add(a) for a in sorted({abs(lit) for lit, s, e in rings})}
        variable_jobs.extend(markers.values())
        senders = []
        for i, (a, q, tokens) in enumerate(aux+[(0, p, variable_jobs)]):
            anchor = add(a, *tokens)
            y = add(a)
            w = add(self.receiver+1+i, y)
            add(self.receiver, q, w)
            senders.append((q, anchor, y))
        self.traces = []
        for bit in (0, 1):
            words = {a: list(s[bit]) for a, s in starts.items()}
            for lit, entry, out in rings:
                yes = (lit > 0) == bool(bit)
                words.setdefault(abs(lit), []).extend((out, entry) if yes else (entry, out))
            for a, marker in markers.items():
                words[a].append(marker)
            seq = linearize(self.down, (1 << len(self.down))-1, senders+list(words.values()))
            if seq is None:
                raise AssertionError("uniform order must exist")
            self.traces.append(seq)
        self.incoming = 2*(3*k+3)+k
        self.overhead = 0
        for seq in self.traces:
            z = Deadlines(self.down, self.teams, seq)
            other = {(i, r) for i, r in z.changes(seq) if r != self.receiver}
            assert other == {(i, r) for i, r in z.triggers if r != self.receiver}
            self.overhead += len(other)
        self.budget = self.incoming+self.overhead
