"""Emit and verify one native spelling index for every whole-file assignment."""

import argparse
from collections import defaultdict
import ctypes as c
from functools import reduce
from hashlib import sha256
import json
from operator import or_
from pathlib import Path
from random import Random
from string import Template
import subprocess
import sys
from tempfile import TemporaryDirectory

from spelling_cost import Work, bits
from spelling_files import assemble, expanded, pinned
from spelling_layout import START, optimize
from spelling_program import Graph, emit, next_probe
from spelling_source import require


class Policy:
    """Remember only adaptive decisions while sampled negatives survive."""

    def __init__(self, work):
        self.work = work
        self.dag = Graph(work)
        self.codes = {}

    def build(self, table, keys, rows, free):
        self.work.charge("decisions", 1)
        if not keys or not rows:
            return 1
        j = next_probe(table, keys, rows, free)
        require(free >> j & 1)
        arcs = tuple((b, self.build(table, keys & p, rows & p, free ^ (1 << j)))
                     for b, p in sorted(table.columns[j].items()) if p & keys and p & rows)
        return self.dag.intern((j, arcs))

    def verify(self, table, keys, rows, free, q):
        self.work.charge("contexts", 1)
        if not keys or not rows:
            require(q == 1)
            return
        j, arcs = self.dag.nodes[q]
        require(j == next_probe(table, keys, rows, free) and free >> j & 1)
        col = table.columns[j]
        edges = dict(arcs)
        require(edges.keys() == {b for b, p in col.items() if p & keys and p & rows})
        for b, p in col.items():
            if p & keys:
                self.verify(table, keys & p, rows & p, free ^ (1 << j), edges.get(b, 1))

    def dispatch(self, scope, values, mask=0):
        """Negative IDs encode decisions on physical file bits."""
        if not scope:
            return values[mask]
        k = scope & -scope
        a = self.dispatch(scope ^ k, values, mask)
        b = self.dispatch(scope ^ k, values, mask | k)
        if a == b:
            return a
        return self.codes.setdefault((k.bit_length() - 1, a, b), -1 - len(self.codes))

    def finish(self, a):
        def address(v):
            return v if v >= 0 else len(self.dag.nodes) - 1 - v

        for j, row in [(0, ()), (0, ())] + self.dag.nodes[2:]:
            a["pos"].append(j)
            a["offset"].append(len(a["testbyte"]))
            for b, child in row:
                a["testbyte"].append(b)
                a["nextid"].append(child)
        a["offset"].append(len(a["testbyte"]))
        a["program"] = [address(x) for x in a["program"]]
        for i, u, v in self.codes:
            a["flag"].append(i)
            a["lo"].append(address(u))
            a["hi"].append(address(v))


def catalog(a, tables, models):
    words, codes = {}, {}
    a["clause"].append(0)

    def guard(negative, positive):
        if negative & positive:
            return 0
        key = negative, positive
        if key not in codes:
            codes[key] = len(a["clause"])
            for k in bits(negative | positive):
                a["literal"].append(2 * (k.bit_length() - 1) + int(bool(k & positive)))
            a["clause"].append(len(a["literal"]))
        return codes[key]

    for n in range(max(tables) + 1):
        a["firstword"].append(len(a["guard"]))
        a["textbase"].append(len(a["text"]))
        if n not in tables:
            continue
        t, model = tables[n], models[n]
        words[n] = list(bits(t.optional | t.fixed))
        for k in words[n]:
            a["text"].extend(t.words[k.bit_length() - 1])
            a["guard"].append(guard(*model.logic[k]) if k & t.optional else 0)

    a["firstword"].append(len(a["guard"]))
    for n in range(max(tables) + 1):
        code = 0
        if n in tables and not tables[n].fixed:
            clauses = models[n].logic.values()
            code = guard(reduce(or_, (a for a, b in clauses), 0),
                         reduce(or_, (b for a, b in clauses), 0))
        a["alive"].append(code)
    return words


def updates(a, terms, count, origin):
    links = [[] for _ in range(count)]
    a["orientation"] = [origin >> j & 1 for j in range(count)]
    for i, (m, row) in enumerate(terms.items()):
        a["fan"].append(len(a["owner"]))
        a["degree"].append((m & ~origin).bit_count())
        for b in bits(m):
            links[b.bit_length() - 1].append(i)
        for j, v in row:
            a["owner"].append(j)
            a["change"].append(2 * abs(v) + int(v < 0))
    a["fan"].append(len(a["owner"]))
    for row in links:
        a["updates"].append(len(a["product"]))
        a["product"].extend(row)
    a["updates"].append(len(a["product"]))
    costs = [sum(a["fan"][k+1] - a["fan"][k] for k in row) for row in links]
    return costs.index(max(costs)), max(costs)


def render_runtime(header, limit, *, count=0, mutable=False):
    """Inline shared guards and lookup in the standalone generated C source."""
    require(0 < limit < 65536 and 0 <= count <= 255)
    folder = Path(__file__).parent
    body = (folder / header).read_text()
    for name in ("file_guard.h.in", "file_lookup.h.in"):
        marker = f'#include "{name}"\n'
        require(body.count(marker) == 1)
        body = body.replace(marker, (folder / name).read_text())
    prefix = f"#define FILE_COUNT {count}\n" if count else ""
    return prefix + f"#define FILE_KEY_LIMIT {limit}\n" + Template(body).substitute(
        literal="bit_at(s, u >> 1)" if count else "s->flags[u >> 1]",
        decision="bit_at(s, flag[t])" if count else "s->flags[flag[t]]",
        qualifier="" if mutable else "const ")


def compile_index(tables, models, menus, count, origin, work):
    require(0 < count <= 255 and 0 <= origin < 1 << count)
    require(tables and list(tables) == sorted(tables) == list(models))
    a = defaultdict(list)
    policy = Policy(work)
    words = catalog(a, tables, models)
    terms = defaultdict(list)
    polys = expanded(models, menus, origin, work)
    for n in range(max(tables) + 1):
        a["roots"].append(len(a["rootpos"]))
        if n not in tables:
            continue
        model, t = models[n], tables[n]
        require(t.mass * n < 1 << 32 and model.optional < 1 << count)
        require(menus[n] and menus[n] == sorted(set(menus[n])))
        for i in menus[n]:
            require(0 <= i < n)
            j = len(a["rootpos"])
            a["rootpos"].append(i)
            a["first"].append(len(a["label"]))
            free = ((1 << n) - 1) ^ (1 << i)
            row = next(polys)
            initial = t.mass + sum(r[0] for m, r in model.roots[i])
            require(initial == t.mass + sum(w for m, w in row.items() if m & origin == m))
            a["initcost"].append(initial)
            for m, v in sorted(row.items()):
                if m:
                    terms[m].append((j, v))

            for byte, scope, _, tab in model.details[i]:
                part = t.columns[i][byte]
                a["label"].append(byte)
                a["posting"].append(len(a["member"]))
                a["member"].extend(u for u, k in enumerate(words[n]) if k & part)
                work.charge("rows", len(tab), 2_000_000)
                values = {}
                for x, keys in tab.items():
                    rows = t.sample & part & ~keys
                    q = policy.build(t, keys, rows, free)
                    policy.verify(t, keys, rows, free, q)
                    values[x] = q
                a["program"].append(policy.dispatch(scope, values))
    a["roots"].append(len(a["rootpos"]))
    a["first"].append(len(a["label"]))
    a["posting"].append(len(a["member"]))
    policy.finish(a)
    pivot, peak = updates(a, terms, count, origin)
    for key in ("literal", "nextid", "flag", "lo", "hi", "product", "degree", "owner", "change"):
        a.setdefault(key, [])
    limit = max(map(len, words.values()))
    require(0 < limit < 65536)
    runtime = render_runtime("file_index.h", limit)
    source, size = emit(a, runtime=runtime)
    return source, size, a, pivot, peak


def verify(source, tables, pairs, stable, menus, origin, pivot, peak, work, *, extra=128):
    with TemporaryDirectory() as folder:
        src = Path(folder) / "index.c"
        lib = src.with_suffix(".so")
        src.write_text(source)
        options = ["-dynamiclib"] if sys.platform == "darwin" else ["-shared", "-fPIC"]
        subprocess.run(["cc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Werror",
                        *options, src, "-o", lib], check=True)
        f = c.CDLL(str(lib))
        f.size_state.restype = c.c_size_t
        f.init.argtypes = [c.c_void_p]
        f.init.restype = None
        for func in (f.toggle, f.touches, f.selected, f.weighted, f.score_at):
            func.argtypes = [c.c_void_p, c.c_uint]
        f.score_at.restype = f.weighted.restype = c.c_uint32
        f.lookup.argtypes = [c.c_void_p, c.c_char_p, c.c_size_t]
        f.measured.argtypes = [*f.lookup.argtypes, c.POINTER(c.c_uint)]
        steps = c.c_uint()
        state = c.create_string_buffer(f.size_state())
        f.init(state)
        mask = 0
        previous = {}

        def check(force=False):
            cursor = 0
            observed = defaultdict(set)
            for word in assemble(pairs, stable, mask):
                observed[len(word)].add(word)
            work.charge("unions", sum(map(len, observed.values())))
            for n, t in tables.items():
                d = t.encode(observed[n])
                if force or previous.get(n, (None,))[0] != d:
                    work.charge("reference", sum(map(len, t.columns)))
                    scores = t.direct(d)
                    if d:
                        cost, pos = min((scores[j], j) for j in menus[n])
                        require(cost == min(scores))
                        cost += t.mass
                    else:
                        cost, pos = 0, -1
                    previous[n] = d, cost, pos
                    for word in t.words + [bytes([b]) * n for b in (0, 128, 255)]:
                        ok, probes = t.lookup(d, pos, word)
                        require(ok == (word in observed[n]))
                        require(f.measured(state, word, n, c.byref(steps)) == 2 * probes + ok)
                        work.charge("cases", 1)
                        work.charge("probes", probes)
                        work.charge("candidates", steps.value)
                    if force:
                        for j in menus[n]:
                            require(f.score_at(state, cursor) == t.mass + scores[j])
                            work.charge("all_scores", 1)
                            cursor += 1
                _, cost, pos = previous[n]
                require(f.selected(state, n) == pos and f.weighted(state, n) == cost)
                work.charge("lengths", 1)

        def flip(i):
            nonlocal mask
            require(f.toggle(state, i) == 0)
            mask ^= 1 << i

        check(True)
        count = len(pairs)
        all_files = (1 << count) - 1
        require(f.toggle(state, count) == -1 and f.lookup(state, b"", 0) == 0)
        rng = Random(475)
        for i in [*range(count), *reversed(range(count)), *(rng.randrange(count) for _ in range(extra))]:
            flip(i)
            check(mask in (0, all_files))
        check(True)
        # All logical bits true simultaneously realizes the worst crossing count.
        target = all_files ^ origin
        for k in bits(mask ^ target):
            flip(k.bit_length() - 1)
        check(True)
        for _ in range(2):
            require(f.touches(state, pivot) == peak)
            mask ^= 1 << pivot
            check(True)
        require(mask == target)
        other = c.create_string_buffer(len(state))
        f.init(other)
        for k in reversed(list(bits(target))):
            require(f.toggle(other, k.bit_length() - 1) == 0)
        require(state.raw == other.raw)
        return len(state)


def certify_bytes(a, size, proof):
    """Verify width floors against actual arrays in this particular encoding."""
    def width(values):
        return 1 if max(values) < 256 else 2 if max(values) < 65536 else 4

    for key, floor in proof["width_floors"].items():
        require(256 <= floor <= max(a[key]) and width(a[key]) == 2)
    require(width(a["degree"]) == 1)
    require(len(a["degree"]) == proof["products"] == len(a["fan"]) - 1)
    require(len(a["product"]) == proof["links"])
    require(len(a["change"]) == proof["attachments"] == len(a["owner"]))
    variable = {"change", "owner", "fan", "product", "degree"}
    fixed = 2 + sum(width(row or [0]) * (len(row) or 1)
                    for key, row in a.items() if key not in variable)
    require(fixed + proof["minimum"] == size)
    return fixed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new directory for index.c and flags.json")
    args = parser.parse_args()
    construction, generation, replay = Work(), Work(), Work()
    flags, pairs, stable, tables, models, menus = pinned(construction)
    proof = optimize(models, menus, construction, START)
    origin = proof["origin"]
    source, size, arrays, pivot, peak = compile_index(
        tables, models, menus, len(flags), origin, generation)
    fixed = certify_bytes(arrays, size, proof)
    state = verify(source, tables, pairs, stable, menus, origin, pivot, peak, replay)
    print(json.dumps(dict(files=len(flags), layout=proof, immutable=size, fixed=fixed,
                          state=state, peak_updates=peak, pivot=flags[pivot],
                          sha256=sha256(source.encode()).hexdigest(), construction=construction,
                          generation=generation, replay=replay), sort_keys=True))
    if args.output:
        args.output.mkdir()
        (args.output / "index.c").write_text(source)
        (args.output / "flags.json").write_text(json.dumps(flags, indent=2) + "\n")


if __name__ == "__main__":
    main()
