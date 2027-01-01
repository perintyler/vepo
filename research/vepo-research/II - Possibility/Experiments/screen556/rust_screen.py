"""Compile two candidate screens from per-chunk syntactic observations."""

from collections import Counter, defaultdict
from itertools import combinations
import re

from attached_rules import TRUE
from attachment_check import modules
from migration_check import require
from rust_inventory import read_inventory


def collisions(a, F, parsed, w):
    """Exclude simultaneous opposite-donor declarations in the same bucket."""
    streams = dict(zip(a.atlas.paths, a.atlas.streams))
    table = defaultdict(list)
    for (p, t, r, g, b, v), names in zip(F, parsed, strict=True):
        for ns, name, kind, lo, hi in names:
            h = streams[p][t][0]
            table[p, ns, name].append((t, h, r, g, kind))
    for (p, ns, name), entries in sorted(table.items()):
        for (t, h, r, g, k), (u, j, s, i, l) in combinations(entries, 2):
            w.charge("pairs", 1)
            if h * j >= 0:
                continue
            require(r == s)
            row = {-r, -g, -i} - {-TRUE}
            if TRUE in row or any(-b in row for b in row):
                continue
            yield (p, ns, name, t, u, k, l, tuple(sorted(row)))


def expand(buf):
    """Expand a restricted use tree, dropping aliases. Reject unsupported syntax."""
    raw = re.fullmatch(b'(?:pub(?:\\([^)]*\\))?\\s+)?use\\s+(.+);', buf, re.S)
    if not raw:
        raise ValueError
    toks = re.findall(b'(?:r#)?[a-zA-Z_]\\w*|::|[{},]|\\S', raw[1])
    toks = [s.decode('ascii') for s in reversed(toks)]

    def take():
        if not toks:
            raise ValueError
        return toks.pop()

    def eat(t):
        if toks and toks[-1] == t:
            take()
            return True
        return False

    def ident():
        t = take()
        if not re.fullmatch('(?:r#)?[a-zA-Z_]\\w*', t, re.ASCII):
            raise ValueError
        return t.removeprefix('r#')

    def walk(prefix):
        while not eat('{'):
            t = ident()
            if eat('::'):
                prefix = prefix + (t,)
                continue
            if eat('as'):
                ident()
            yield (prefix if t == 'self' and prefix else prefix + (t,))
            return
        while not eat('}'):
            yield from walk(prefix)
            if not eat(','):
                if not eat('}'):
                    raise ValueError
                break

    out = list(walk(()))
    if toks:
        raise ValueError
    return out


def endpoint(path, here, files):
    t, *tail = path
    if t == 'crate':
        key = here[:1]
    elif t == 'self':
        key = here
    elif t == 'super':
        key = here[:-1]
        while tail and tail[0] == 'super':
            key = key[:-1]
            tail.pop(0)
    elif t.startswith('vepo_'):
        key = (t,)
    else:
        return None
    if not key or not tail:
        return None
    p = files.get(key + tuple(tail[:-1]))
    if p:
        return (p, tail[-1])


def derive(a, F, inventory, files, w):
    """Require an attached file and a direct provider for supported imports."""
    inverse = {v: k for k, v in files.items()}
    streams = dict(zip(a.atlas.paths, a.atlas.streams))
    providers = defaultdict(set)
    requests = set()
    reach = {}
    for (p, t, r, g, b, v), (names, uses) in zip(F, inventory, strict=True):
        h = streams[p][t][0]
        require(reach.setdefault(p, r) == r)
        for ns, name, k, lo, hi in names:
            providers[p, name].add((h, g))
        for buf in uses:
            w['use'] += 1
            try:
                paths = expand(buf)
            except ValueError:
                w['skipped'] += 1
                continue
            for path in paths:
                w['leaves'] += 1
                target = endpoint(path, inverse[p], files)
                if target:
                    requests.add((p, t, h, r, g, *target))
    out = set()
    proof = []
    for p, t, h, r, g, q, name in sorted(requests):
        heads = providers[q, name]
        # A common request must have a matching source in both donor inventories.
        sides = [sign for sign in (-1, 1) if sign * h >= 0]
        if any(not any(sign * d >= 0 for d, _ in heads) for sign in sides):
            w['no_support'] += 1
            continue
        w['supported'] += 1
        rows = []
        for choices in [{reach[q]}, {i for d, i in heads}]:
            row = ({-g, -r} | choices) - {-TRUE}
            if TRUE in row or any(-z in row for z in row):
                continue
            require(row)
            rows.append(tuple(sorted(row)))
        out.update(rows)
        proof.append((p, t, q, name, rows))
    return (sorted(out), proof)


class Screen:
    def __init__(self, a, chunks, old, new, work):
        self.chunks = chunks
        streams = dict(zip(a.atlas.paths, a.atlas.streams, strict=True))
        inputs = [streams[p][t][1] for p, t, *_ in chunks]
        self.inventory = read_inventory(inputs, work)
        files = modules(old) | modules(new)
        self.imports, self.requests = derive(a, chunks, self.inventory, files, work)
        names = [row for row, _ in self.inventory]
        self.collisions = [row[-1] for row in collisions(a, chunks, names, work)]

    def verify(self, image, x, work):
        """Compare selected chunk inventories with a fresh parse of complete files."""
        predicted = Counter()
        actual = Counter()

        def add(counter, path, info):
            names, uses = info
            counter.update((path, ns, name, kind) for ns, name, kind, *_ in names)
            counter.update((path, buf) for buf in uses)

        active = set()
        model = x | {TRUE: True}
        for (p, t, r, g, *_), info in zip(self.chunks, self.inventory, strict=True):
            if all(model[abs(i)] == (i > 0) for i in (r, g)):
                active.add((p, t))
                add(predicted, p, info)
        parsed = read_inventory(list(image.values()), work)
        for p, info in zip(image, parsed, strict=True):
            add(actual, p, info)
        require(predicted == actual)
        providers = {(k[0], k[2]) for k in actual if len(k) == 4}
        for p, t, q, name, _ in self.requests:
            if (p, t) in active:
                require((q, name) in providers)
        return sum(actual.values())
