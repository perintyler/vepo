"""Read only the pinned public Git tree history. Count index operations, never time."""
import subprocess
from collections import Counter
from hashlib import sha256

from guards import Guard, Leaf, Plan, Region, apply, compose, delete, prefixes, put

TIP = 'd6036f206787580a4b0f6d8548b43e1579589ecf'


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', *args])


def snapshot(commit):
    result = {}
    for record in git('ls-tree', '-rz', '--full-tree', commit).split(b'\0')[:-1]:
        meta, path = record.split(b'\t', 1)
        mode, kind, oid = meta.split()
        assert (kind == b'commit' and mode == b'160000') or kind == b'blob'
        result[path] = Leaf(int(mode, 8), oid)
    return result


def changes(parent, commit):
    base = [parent, commit] if parent else ['--root', commit]
    fields = git('diff-tree', '--raw', '-z', '--no-commit-id', '-r',
                 '--no-renames', '--no-abbrev', *base).split(b'\0')
    assert fields.pop() == b'' and len(fields) % 2 == 0
    edits = []
    for meta, path in zip(fields[::2], fields[1::2]):
        src, dst, before, after, status = meta[1:].split()
        assert status in (b'A', b'D', b'M', b'T')
        old = Leaf(int(src, 8), before) if int(src, 8) else None
        new = Leaf(int(dst, 8), after) if int(dst, 8) else None
        edits.append((path, old, new))
    return sorted(edits, key=lambda x: (x[2] is not None, x[1] is None, x[0]))


def fold(edits, costs):
    level = [put(p, new, old or Guard.ABSENT) if new else delete(p, old)
             for p, old, new in edits]
    costs['atoms'] += len(level)
    while len(level) > 1:
        merged = []
        for l, r in zip(level[::2], level[1::2]):
            costs['compose'] += 1
            costs['parts'] += sum(len(a.roots)+len(a.inputs)+len(a.outputs) for a in (l, r))
            joined = compose(l, r)
            assert joined is not None
            merged.append(joined)
        level = merged + (level[-1:] if len(level) % 2 else [])
    return level[0] if level else Plan()


class Index:
    """Subtree leaf counts include a leaf at the root. All snapshots prefix-free."""
    def __init__(self):
        self.files = {}
        self.counts = Counter()
        self.work = Counter()

    def check(self, condition):
        self.work['shape'] += 1
        return condition

    def leaf(self, p):
        self.work['value'] += 1
        return self.files.get(p)

    def clear(self, p):
        return all(self.check(q not in self.files) for q in prefixes(p))

    def change(self, p, value):
        self.work['write'] += 1
        delta = int(value is not None) - int(p in self.files)
        if value is None:
            del self.files[p]
        else:
            self.files[p] = value
        if delta:
            for q in (*prefixes(p), p):
                self.counts[q] += delta
                self.work['count_update'] += 1

    def serial(self, edits):
        for p, old, new in edits:
            if old is not None:
                assert self.leaf(p) == old
            else:
                assert self.check(self.counts[p] == 0) and self.clear(p)
            self.change(p, new)

    def execute(self, plan):
        expected = Counter()
        roots = set(plan.roots)
        exact = set()
        for p, value in plan.inputs:
            assert isinstance(value, Leaf)
            if self.leaf(p) != value:
                return False
            if p in roots:
                exact.add(p)
                continue
            for q in (*prefixes(p), p):
                expected[q] += 1
                self.work['prepare_count'] += 1
        for r in plan.roots:
            if r in exact:
                continue
            if not self.check(self.counts[r] == expected[r]):
                return False
            if not expected[r] and not self.clear(r):
                return False
        for p, value in plan.updates():
            assert value is None or isinstance(value, Leaf)
            self.change(p, value)
        return True


def main():
    commits = git('rev-list', '--reverse', '--first-parent', TIP).decode().splitlines()
    edits = [changes(a, b) for a, b in zip([None]+commits, commits)]
    print('commits', len(commits), commits[0], commits[-1],
          sha256('\n'.join(commits).encode()).hexdigest(), flush=True)
    serial = Index()
    for rev, changeset in zip(commits, edits):
        serial.serial(changeset)
        assert serial.files == snapshot(rev), rev
    print('serial', dict(serial.work), 'final', len(serial.files), flush=True)
    for size in (1, 8, 32, len(edits)):
        index, costs, plans = Index(), Counter(), []
        for i in range(0, len(edits), size):
            block = [e for part in edits[i:i+size] for e in part]
            plan = fold(block, costs)
            plans.append(plan)
            if block:
                # Corrupt the first guard in the input snapshot, preserving shape.
                p, old, _ = block[0]
                malformed = index.files | {p: Leaf(0o100644, b'bad')}
                assert apply(plan, malformed) is None
                bad = Index()
                for key, value in malformed.items():
                    bad.change(key, value)
                assert not bad.execute(plan) and bad.files == malformed
                costs['rejected'] += 1
            assert index.execute(plan)
            assert index.files == snapshot(commits[min(i+size, len(edits))-1])
        print('block', size, 'plans', len(plans), dict(costs), dict(index.work), flush=True)
        if size == 1:
            orders = Counter()
            for a, b in zip(plans, plans[1:]):
                region = Region(a.roots)
                disjoint = all(r not in region for r in b.roots)
                together, swapped = compose(a, b), compose(b, a)
                assert together is not None
                assert not disjoint or together == swapped
                orders[disjoint, together == swapped, swapped is None] += 1
            print('adjacent (disjoint,commute,reverse impossible)', dict(orders), flush=True)


    tail = [e for part in edits[128:] for e in part]
    old_tree = snapshot(commits[127])
    base, fused = Index(), Index()
    for index in (base, fused):
        for key, value in old_tree.items():
            index.change(key, value)
        index.work.clear()
    base.serial(tail)
    costs = Counter()
    plan = fold(tail, costs)
    assert fused.execute(plan)
    assert base.files == fused.files == serial.files
    print('suffix parent', commits[127], len(old_tree), dict(base.work),
          dict(fused.work), dict(costs))


if __name__ == '__main__':
    main()
