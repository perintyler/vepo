"""Independent finite checks for the in-memory research model, not a benchmark.

Run with python3 -B validate_slices.py. A COUNTEREXAMPLE is a recorded boundary
failure even when every legal-domain check passes.
"""
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import io
import re

import pieces as p


def equal(got, expected):
    if got != expected:
        raise AssertionError((got, expected))


def rejects(kind, op, *args):
    try:
        op(*args)
    except kind:
        return
    raise AssertionError(("expected exception", kind, op.__name__))


def audit(t):
    """Compute bytes and height independently of read(), size(), ranges()."""
    if t is None:
        return b"", 0
    if isinstance(t, p.Leaf):
        if not (0 <= t.start < t.start + t.size <= len(t.source.data)):
            raise AssertionError("invalid leaf bounds")
        s = t.source.data[t.start:t.start + t.size]
        h = 1
    else:
        a, x = audit(t.left)
        b, y = audit(t.right)
        if not a or not b or abs(x - y) > 1:
            raise AssertionError("unbalanced or empty child")
        s, h = a + b, max(x, y) + 1
    equal((t.lines, t.size, t.height), (s.count(b"\n"), len(s), h))
    return s, h


def intervals(n):
    for a in range(n + 1):
        for b in range(a, n + 1):
            yield a, b


def strings(limit):
    for n in range(limit + 1):
        yield from map(bytes, product(b"a\n", repeat=n))


def segmented(s, mask):
    t, start = None, 0
    for j in range(1, len(s) + 1):
        if j == len(s) or mask & (1 << (j - 1)):
            t = p.join(t, p.span(p.Source.pin("segment", s[start:j])))
            start = j
    return t


def exhaustive():
    cases = ranges = edits = searches = selections = 0
    patterns = [(n, re.compile(re.escape(n))) for n in strings(4) if n]
    for s in strings(5):
        rows = list(io.BytesIO(s))
        for mask in range(1 << max(len(s) - 1, 0)):
            cases += 1
            t = segmented(s, mask)
            equal(audit(t)[0], s)
            for a, b in intervals(len(s)):
                ranges += 1
                equal(p.read(t, a, b), s[a:b])
                for insertion in (b"", b"\n", b"\x00\xff", b"x\r\n"):
                    result = p.splice(t, a, b, insertion)
                    oracle = s[:a] + insertion + s[b:]
                    equal(audit(result)[0], oracle)
                    equal(p.read(result), oracle)
                    edits += 1
            for a, b in intervals(len(rows) + 1):
                selections += 1
                equal(p.lines(t, a + 1, b + 1), (b"".join(rows[a:b + 1]), len(rows)))
            for needle, pattern in patterns:
                searches += 1
                equal(list(p.matches(t, needle)), [m.start() for m in pattern.finditer(s)])
            equal(p.read(t), s)
    print("PASS exhaustive", cases, "segmentations", ranges, "ranges", edits,
          "splices", searches, "searches", selections, "line selections")


def rotations():
    held = []
    for pick in (lambda n: 0, lambda n: n, lambda n: n // 2,
                 lambda n: 0 if n % 2 else n):
        t, oracle = None, b""
        for i in range(128):
            pos = pick(len(oracle))
            byte = bytes([i])
            t = p.splice(t, pos, pos, byte)
            oracle = oracle[:pos] + byte + oracle[pos:]
            equal(audit(t)[0], oracle)
            held.append((t, oracle))
        for i in range(len(oracle) + 1):
            a, b = p.split(t, i)
            equal(audit(a)[0], oracle[:i])
            equal(audit(b)[0], oracle[i:])
            equal(audit(p.join(a, b))[0], oracle)
        while oracle:
            pos = pick(len(oracle) - 1)
            t = p.splice(t, pos, pos + 1, b"")
            oracle = oracle[:pos] + oracle[pos + 1:]
            equal(audit(t)[0], oracle)
        equal(t, None)
    for t, oracle in held:
        equal(p.read(t), oracle)
    print("PASS end, front, middle and alternating insertion/deletion with",
          len(held), "retained roots")


def forks():
    rng = Random(8049)
    initial = b"\r\n" + "龟😀".encode() + b"\xff"
    v = p.Version("example", p.span(p.Source.pin("base", initial)), True)
    tasks = [(p.Task(v), initial)]
    history = [(v, initial)]
    for i in range(200):
        k = rng.randrange(len(tasks))
        task, before = tasks[k]
        if i % 9 == 0:
            tasks.append((task.fork(), before))
        parent = task.head
        a, b = sorted(rng.choices(range(len(before) + 1), k=2))
        data = rng.choice([b"", b"c", b"\r", b"\n", b"\0", b"e\xcc\x81"])
        payload = bytearray(data)
        new = task.edit(parent, a, b, payload)
        payload[:] = b"mutated later"
        after = before[:a] + data + before[b:]
        tasks[k] = (task, after)
        history.append((new, after))
        rejects(p.Stale, task.edit, parent, 0, 0, b"old")
        rejects(p.Stale, task.publish, replace(new), parent)
        rejects(ValueError, task.edit, new, 0, len(after) + 1, b"")
        equal(task.head is new, True)
        for sibling, expected in tasks:
            equal(p.read(sibling.head.body), expected)
            equal((sibling.head.path, sibling.head.executable), ("example", True))
    for version, expected in history:
        equal(p.read(version.body), expected)
    print("PASS", len(tasks), "tasks", len(history), "historical revisions, stale and invalid writes")


def storage():
    data = b"aaaa\r\nbbbb\xff\0xyz"
    src = p.Source.pin("test", data)
    selections = 0
    for width in (1, 2, 4, 7, 16):
        for mode in ("wrong", "short", "long", "error", "torn"):
            calls = []

            def checkout(a, b):
                calls.append(("host", a, b))
                if mode == "error":
                    raise OSError("unavailable")
                if mode == "short":
                    return data[a:b-1]
                if mode == "long":
                    return data[a:b] + b"!"
                if mode == "torn" and a // width % 2 == 0:
                    return data[a:b]
                return bytes([data[a] ^ 1]) + data[a+1:b]

            def fallback(a, b):
                calls.append(("base", a, b))
                return data[a:b]

            base = p.span(p.Indexed.index(src, width, checkout, fallback))
            root = p.splice(base, 2, 9, b"oa\n")
            flat = data[:2] + b"oa\n" + data[9:]
            equal(p.read(root, 2, 5), b"oa\n")
            equal(calls, [])
            for a, b in intervals(len(flat)):
                selections += 1
                equal(p.read(root, a, b), flat[a:b])
            equal(p.lines(root, 1, 2), (flat, 2))
            equal(list(p.matches(root, flat)), [0])
            for kind, a, b in calls:
                equal(a % width, 0)
                equal(b, min(a + width, len(data)))

    # When a later block is missing, a streaming match can precede the error.
    def partial(a, b):
        if a:
            raise OSError("later block lost")
        return data[a:b]

    corrupt = p.span(p.Indexed.index(src, 4, partial, partial))
    equal(p.read(corrupt, 0, 4), b"aaaa")
    rejects(OSError, p.read, corrupt)
    hits = p.matches(corrupt, b"aa")
    equal(next(hits), 0)
    rejects(OSError, list, hits)
    print("PASS", selections, "indexed ranges, five provider faults, late streaming error")


def boundaries():
    """Probe unsupported caller behavior separately from the valid-domain tests."""
    base = p.Version("example", p.span(p.Source.pin("seed", b"abc")))
    for a, b, payload, label in ((0.25, 1, b"X", "fractional offset"),
                                 (True, 2, b"Y", "boolean offset"),
                                 (1, 1, 3, "integer payload")):
        task = p.Task(base)
        try:
            published = task.edit(task.head, a, b, payload)
        except (TypeError, ValueError):
            equal(task.head is base, True)
            print("REJECT", label)
            continue
        try:
            value = repr(p.read(published.body))
        except TypeError:
            value = "unreadable revision (TypeError)"
        print("COUNTEREXAMPLE", label, "published", value)
    parent = p.Task(base)
    sibling = parent.fork()
    try:
        sibling.edit(parent.head, 0, 1, b"Z")
    except p.Stale:
        print("REJECT sibling token")
    else:
        print("LIMIT same-root sibling accepted parent token", p.read(sibling.head.body))
    equal(p.read(parent.head.body), b"abc")
    # A stale proposal and a freshly fetched expected token are separate values.
    old_proposal = replace(base, body=p.splice(base.body, 0, 1, b"A"))
    current = parent.edit(base, 2, 3, b"C")
    rejects(p.Stale, parent.publish, base, old_proposal)
    parent.publish(current, old_proposal)
    print("LIMIT explicit publish can replace unrelated newer changes", p.read(parent.head.body))


if __name__ == "__main__":
    print("pieces.py SHA256", sha256(Path(p.__file__).read_bytes()).hexdigest())
    print("validate_slices.py SHA256", sha256(Path(__file__).read_bytes()).hexdigest())
    exhaustive()
    rotations()
    forks()
    storage()
    boundaries()
