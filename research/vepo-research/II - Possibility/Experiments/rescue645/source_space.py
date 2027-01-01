"""Construct an existential source model and check selected attached images."""

from collections import defaultdict
from functools import cache
from struct import pack
import subprocess

from attached_inverse import invert, lift, observe, satisfies
from attached_ordinal import fingerprint
from attached_rules import TRUE, fixed_points, forest, project
from attachment_check import ROOT, SOURCE, modules
from call_inventory import reparse
from caller_projection import eliminate
from donor_response import labels
from item_family import relation, segments
from migration_check import require
from occurrence_counts import terms
from order_blocks import Work
from rust_screen import Screen
from source_ordinal import Atlas, digest, injective, quotient


class Streams:
    """Only the stream relation is needed here. No vote index is built."""

    materialize = Atlas.materialize
    validate = Atlas.validate

    def __init__(self, old, new, work):
        self.paths, variables, self.streams = segments(old, new, work)
        for state in (old, new):
            expected = {p for p, b in state.items() if b and SOURCE.fullmatch(p)}
            require(set(modules(state).values()) == expected)
        injective(self.streams, len(variables), work)
        self.ids = set(range(1, len(variables)+1))
        self.clauses = relation(old, new, self.paths, self.streams, work)
        self.rep, self.reduced = quotient(self.ids, self.clauses, work)


def reach_gates(atlas, parents):
    """Even a file with no switched occurrences can need a reach gate."""
    gates = {}
    last = max(atlas.ids, default=0)

    def either(literals):
        row = set(literals) - {-TRUE}
        if TRUE in row or any(-t in row for t in row):
            return TRUE
        if not row:
            return -TRUE
        if len(row) == 1:
            return next(iter(row))
        return gates.setdefault(tuple(sorted(row)), last+len(gates)+1)

    @cache
    def reach(path):
        if ROOT.fullmatch(path):
            return TRUE
        by = defaultdict(set)
        for parent, guard in sorted(parents[path]):
            by[parent].add(guard or TRUE)
        require(by)
        return either(-either([-reach(p), -either(group)]) for p, group in by.items())

    for path in atlas.paths:
        if SOURCE.fullmatch(path):
            reach(path)
    require(last+len(gates) < TRUE)
    return {i: row for row, i in gates.items()}


def recover(rows, hidden, work):
    pending, tail, archive = eliminate(hidden, rows, work, 1000000)
    require(not pending)
    steps = [(i, [tuple(t for t in row if t != i) for row in positive])
             for i, positive in reversed(archive)]
    return steps, tail


class Existential:
    def __init__(self, old, new, work):
        atlas = self.atlas = Streams(old, new, work)
        self.occ, parents = forest(atlas)
        self.source = set(self.occ)
        private = set(atlas.rep.values()) - self.source
        self.rows, self.archive = project(private, atlas.reduced, work)
        require(all(abs(t) in self.source for row in self.rows for t in row))
        self.gates = reach_gates(atlas, parents)
        self.clauses = fixed_points(self.rows, {}, self.gates, [])
        # Donor inversion skips switches already observed in that donor.
        left, right = [self.hidden(observe(atlas.paths, state, work)) for state in (old, new)]
        common = left & right
        suffix, residual = recover(self.rows, common, work)
        self.rules = (recover(residual, left-common, work)[0]
                      + recover(residual, right-common, work)[0] + suffix)

    def hidden(self, image):
        return {i for i, paths in self.occ.items()
                if not any(p in image or ROOT.fullmatch(p) for p in paths)}


def shapes(binary, buffers, work):
    data = bytearray()
    for buf in buffers:
        require(0 < len(buf) < 2**21 and b'\r' not in buf and not buf.startswith(b'\xef\xbb\xbf'))
        work.charge("summary_bytes", len(buf))
        data.extend(pack("<I", len(buf)))
        data.extend(buf)
    data.extend(bytes(4))
    output = subprocess.check_output([binary, "--summary"], input=data)
    require(len(output) <= 80_000_000)
    codes = list(map(int, output.splitlines()))
    require(len(codes) == len(buffers) and all(-2 <= c <= 3 for c in codes))
    return codes


def seam_guards(chunks, blobs, codes, work):
    """Forbid an item followed by a file attribute at a reached path."""
    groups = defaultdict(list)
    require(len(chunks) == len(blobs) == len(codes))
    for j, (path, pos, *_) in enumerate(chunks):
        require(0 <= codes[j] <= 3)
        require(not groups[path] or chunks[groups[path][-1]][1] < pos)
        groups[path].append(j)
    rules = set()
    for indices in groups.values():
        for ix, j in enumerate(indices):
            r, g = chunks[j][2:4]
            for k in indices[ix+1:]:
                work.charge("seams", 1)
                q, h = chunks[k][2:4]
                require(r == q and (blobs[j].endswith(b'\n') or h == -g))
                if codes[j] & 2 and codes[k] & 1:
                    c = {-r, -g, -h} - {-TRUE}
                    if TRUE in c or any(-t in c for t in c):
                        continue
                    require(c)
                    work.charge("cuts", 1, 100000)
                    rules.add(tuple(sorted(c)))
    return sorted(rules)


class SourceSpace:
    def __init__(self, old, new, binary):
        self.old, self.new = old, new
        work = self.discovery = Work()
        self.a = Existential(old, new, work)
        self.chunks = [(*z, 0) for z in terms(self.a)]
        self.screen = Screen(self.a, self.chunks, old, new, work)
        self.clauses = self.a.clauses + self.screen.imports + self.screen.collisions
        self.mapping = digest([fingerprint(old), fingerprint(new), self.chunks, self.clauses])
        streams = dict(zip(self.a.atlas.paths, self.a.atlas.streams, strict=True))
        blobs = [streams[p][t][1] for p, t, *_ in self.chunks]
        self.guards = seam_guards(self.chunks, blobs, shapes(binary, blobs, work), work)

    def audit(self, inventory, x, expect_failure=False):
        """Preserve the selected hidden model. Inversion verifies only the visible image."""
        w = Work()
        require(all(satisfies(row, x) for row in inventory.clauses))
        a = self.a
        full = lift(a.atlas, {i: x[i] for i in a.source}, a.archive)
        files = observe(a.atlas.paths, a.atlas.materialize(full), w)
        steps, _ = recover(a.rows, a.hidden(files), w)
        z, _ = invert(a.atlas, files, a.source, steps, a.archive, w)
        for i, row in a.gates.items():
            z[i] = satisfies(row, z)
        require(labels(self.chunks, z) == labels(self.chunks, x))
        paths = sorted(files)
        codes = shapes(inventory.binary, [files[p] for p in paths], w)
        failed = [p for p, code in zip(paths, codes, strict=True) if code < 0]
        require(bool(failed) == expect_failure)
        result = dict(image=fingerprint(files), paths=len(files), size=sum(map(len, files.values())),
                      hidden_differences=sorted(i for i in z if z[i] != x[i]),
                      inverse_feasible=all(satisfies(c, z) for c in inventory.clauses+self.guards),
                      failed=failed, work=w)
        if not expect_failure:
            result["screen"] = self.screen.verify(files, x, w)
            result["calls"] = reparse(files, inventory.records, self.chunks, x, w)
            result["grounded"] = inventory.verify(files, x)
        return files, result
