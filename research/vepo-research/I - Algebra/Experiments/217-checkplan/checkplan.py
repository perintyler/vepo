"""Check a proposed causal cut mask and materialize a violating global prefix."""
from progress import _bits


def linearize(down, state, words):
    """Return one legal interleaving on an ideal, or None for a cycle."""
    need = {i: down[i] ^ (1 << i) for i in _bits(state)}
    for word in words:
        for u, v in zip(word, word[1:]):
            need[v] |= 1 << u
    output = []
    done = 0
    while state != done:
        old = done
        for i in _bits(state & ~done):
            if not need[i] & ~done:
                output.append(i)
                done |= 1 << i
        if done == old:
            return None
    return tuple(output)


def evidence(z, r, cuts, path):
    """Replay supplied labels at the end of a legal global word."""
    histories = {a: [] for a in z.masks}
    for i in path:
        histories[z.base.owners[i]].append(i)
    known = 0
    for a, history in histories.items():
        word = tuple(history)
        if a != r and word in z.ids:
            while word and not cuts >> z.ids[word] & 1:
                word = word[:-1]
        known |= z.ports.lower(sum(1 << v for v in word))
    return known


def violation(z, r, cuts):
    """Use exact CAUSAL rows. Return (target, ready history) or None."""
    if z.relax:
        raise ValueError("need exact rows")
    row = next((e for e in sorted(z.rows[r]) if not e & cuts), None)
    if row is None:
        return None
    prefixes = {}
    for w, i in z.ids.items():
        if row >> i & 1:
            a = z.base.owners[w[0]]
            if len(w) > len(prefixes.get(a, ())):
                prefixes[a] = w
    state = z.ports.lower(sum(1 << v for w in prefixes.values() for v in w))
    for j in _bits(z.masks[r] & ~state):
        x = state | (z.ports.down[j] ^ (1 << j))
        path = linearize(z.ports.down, x, prefixes.values())
        if path is not None and z.ports.parents[j] & ~evidence(z, r, cuts, path):
            return j, path
    raise AssertionError("unrealized exact row")


class Rings:
    """CNF with nonzero signed integers, distinct variables within each clause."""
    def __init__(self, clauses):
        clauses = [tuple(c) for c in clauses]
        if not clauses or any(0 in c or len(set(map(abs, c))) != len(c) for c in clauses):
            raise ValueError("invalid clauses")
        k = max((abs(v) for c in clauses for v in c), default=0)
        self.u, self.v = k+1, k+2
        self.receiver = k+4
        self.teams = [0]
        self.down = [1]
        self.pairs = []
        for clause in clauses:
            ring = clause + (self.u, -self.v)
            base = len(self.down)
            for lit in ring:
                self.teams.append(abs(lit))
                self.down.append(1 | (1 << len(self.down)))
            for i, lit in enumerate(ring):
                start = len(self.down)
                end = base+i
                self.teams.append(abs(lit))
                self.down.append((1 << start) | self.down[base+(i-1)%len(ring)])
                self.pairs.append((lit, start, end))
        self.anchor = len(self.down)
        self.teams.extend([0, 0, k+3, k+4])
        self.down.extend([(2 << self.anchor)-1, 2 << self.anchor,
                          6 << self.anchor, (14 << self.anchor) | 1])
        self.traces = (self.order(set()), self.order(set(self.teams)))

    def order(self, true):
        """Choose a bit per variable, with dummy variables included."""
        words = {}
        for lit, entry, exit_job in self.pairs:
            yes = (abs(lit) in true) == (lit > 0)
            words.setdefault(abs(lit), []).extend(
                (exit_job, entry) if yes else (entry, exit_job))
        positions = list(words.values()) + [(0, self.anchor, self.anchor+1)]
        return linearize(self.down, (1 << len(self.down))-1, positions)

    def cuts(self, z):
        bad_u = next(i for i in self.traces[1] if self.teams[i] == self.u)
        bad_v = next(i for i in self.traces[0] if self.teams[i] == self.v)
        return sum(1 << z.ids[i,] for i in (bad_u, bad_v, self.anchor+2))
