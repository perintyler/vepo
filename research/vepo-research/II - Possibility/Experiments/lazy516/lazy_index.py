"""Choose optimal first probes lazily with a single invalidation word."""

import argparse
from collections import Counter, defaultdict
import ctypes as c
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from budget_index import native
from file_index import compile_index, render_runtime
from spelling_cost import Work, bits
from spelling_cover import difference, witness
from spelling_files import assemble, pinned
from spelling_layout import optimize, START
from spelling_program import emit
from spelling_roots import polynomial
from spelling_source import require


def restrict(row, bit, value):
    result = {m: c for m, c in row.items() if not m & bit}
    if value:
        for m, c in row.items():
            if m & bit:
                result[m ^ bit] = result.get(m ^ bit, 0) + c
    return {m: c for m, c in result.items() if c}


def winner(scores, old):
    def key(j):
        return sum(c for m, c in scores[j].items() if m & old == m), j
    return min(scores, key=key)


def dependencies(scores, scope, work):
    """Return an off-bit assignment witnessing each label-changing flip."""
    tests = {}
    support = 0
    for i in scores:
        for j in scores:
            if i == j:
                continue
            # Strict positivity means i wins this pair, including ties by index.
            row = difference(scores[j], scores[i])
            row[0] = row.get(0, 0) + int(i < j)
            tests[i, j] = row
            for m in row:
                support |= m
    require(not support & ~scope)

    def probe(b):
        low = {k: restrict(row, b, False) for k, row in tests.items()}
        high = {k: restrict(row, b, True) for k, row in tests.items()}
        for i in scores:
            win = [low[i, j] for j in scores if j != i]
            for j in scores:
                if j == i:
                    continue
                work.charge("oracles", 1)
                x = witness(win + [high[j, i]], scope ^ b, 0, work)
                if x is not None:
                    require(not x & b and winner(scores, x) == i and winner(scores, x | b) != i)
                    return x
        return None

    result = {}
    for b in bits(support):
        x = probe(b)
        if x is not None:
            result[b] = x
    return result


def translate(scores, support):
    """Fix irrelevant off bits to zero and remove the modal coefficient."""
    keys = sorted(scores)
    terms = {}
    for mask in sorted(set().union(*scores.values())):
        if mask & ~support:
            continue
        row = [scores[j].get(mask, 0) for j in keys]
        counts = Counter(row)
        ref = min(counts, key=lambda a: (-counts[a], abs(a), a))
        delta = {i: v-ref for i, v in enumerate(row) if v != ref}
        require(all(delta.get(i, 0) + ref == x for i, x in enumerate(row)))
        if delta:
            terms[mask] = delta
    for i in range(len(keys)):
        require(sum(abs(row.get(i, 0)) for row in terms.values()) < 1 << 31)
    return terms


def compile_lazy(count, tables, models, menus, eager, work):
    """Keep exactly the eager probe, candidate and membership programs."""
    removed = {"orientation", "fan", "degree", "owner", "change", "updates",
               "product", "initcost"}
    arrays = {k: v for k, v in eager.items() if k not in removed}
    for name in ("cache_id", "input_off", "input_bit", "term_off", "mask",
                 "end_at", "dest", "coeff"):
        arrays[name] = []
    require(0 < count <= 255)
    dirty = [0] * count
    proofs = {}
    for n in range(max(tables)+1):
        k = len(proofs)
        arrays["cache_id"].append(k)
        if n not in tables or len(menus[n]) == 1:
            continue
        model = models[n]
        scores = {}
        for j in menus[n]:
            terms = [(m, {x ^ m: y for x, y in row.items()}) for m, row in model.roots[j]]
            scores[j] = polynomial(terms, work)
        hits = dependencies(scores, model.optional, work)
        proofs[n] = hits
        support = sum(hits)
        require(k < 64 and support.bit_count() <= 32 and support < 1 << count)
        require(sorted(scores) == menus[n] and len(scores) <= 128)
        arrays["input_off"].append(len(arrays["input_bit"]))
        for b in bits(support):
            i = b.bit_length()-1
            dirty[i] |= 1 << k
            arrays["input_bit"].append(i)
        arrays["term_off"].append(len(arrays["mask"]))
        for mask, row in translate(scores, support).items():
            compact = sum(1 << j for j, b in enumerate(bits(support)) if b & mask)
            arrays["mask"].append(compact)
            arrays["end_at"].append(len(arrays["coeff"]))
            for j, c in row.items():
                arrays["dest"].append(j)
                arrays["coeff"].append(2*abs(c) + int(c < 0))
    arrays["end_at"].append(len(arrays["coeff"]))
    arrays["input_off"].append(len(arrays["input_bit"]))
    arrays["term_off"].append(len(arrays["mask"]))
    arrays["dirty_lo"] = [x & 0xffffffff for x in dirty]
    arrays["dirty_hi"] = [x >> 32 for x in dirty]
    limit = max((t.optional | t.fixed).bit_count() for t in tables.values())
    code = f"#define CACHE_COUNT {max(1, len(proofs))}\n"
    code += render_runtime("lazy_index.h", limit, count=count, mutable=True)
    source, size = emit(arrays, runtime=code)
    return source, size, proofs


def verify(source, eager, proofs, tables, pairs, stable, extra=512):
    count = len(pairs)
    results = {}
    with native(eager) as old, native(source) as prod, native("#define VEPO_LAZY_INDEX_TEST\n" + source) as new:
        old.touches.argtypes = old.toggle.argtypes
        require(prod.size_state() == new.size_state())
        cells = (c.c_uint64 * 5).in_dll(new, "counts")
        original = c.create_string_buffer(old.size_state())
        state = c.create_string_buffer(new.size_state())
        old.init(original)
        prod.init(state)
        mask = 0
        checks = Work()

        def move(x):
            nonlocal mask
            for b in bits(mask ^ x):
                i = b.bit_length()-1
                require(old.toggle(original, i) == prod.toggle(state, i) == 0)
                checks.charge("flips", 1)
            mask = x

        def compare(n):
            j = prod.selected(state, n)
            require(j == old.selected(original, n))
            checks.charge("comparisons", 1)
            return j

        # Warm each affected position, cross the witnessing edge, then restore.
        full = (1 << count) - 1
        for n, hits in proofs.items():
            for b, off in hits.items():
                move(full ^ off)
                a = compare(n)
                move(mask ^ b)
                require(compare(n) != a)
                move(mask ^ b)
                require(compare(n) == a)
                checks.charge("witnesses", 1)
        for lengths in [list(tables), list(reversed(tables))]:
            move(0)
            for n in lengths:
                compare(n)
            for k, i in enumerate([count-1, 0, count-1, 0]):
                move(mask ^ (1 << i))
                for n in lengths[k % 3::3]:
                    compare(n)
            for n in lengths:
                compare(n)
        results["dependencies"] = dict(checks)

        for mode in ("rare", "sparse", "all", "membership"):
            old.init(original)
            new.init(state)
            require(new.toggle(state, count) == -1)
            for i in range(len(cells)):
                cells[i] = 0
            rng = Random(513)
            flips = [*range(count), *reversed(range(count)), *(rng.randrange(count) for _ in range(extra))]
            seen = {}
            mask = 0
            work = Work()
            for step, i in enumerate(flips):
                updates = old.touches(original, i)
                require(updates >= 0 and new.toggle(state, i) == 0)
                work.charge("signed", updates)
                mask ^= 1 << i
                if mode == "rare" and step % 64:
                    continue
                if mode == "membership":
                    if step >= 2*count and step % 8:
                        continue
                    keys = assemble(pairs, stable, mask)
                    active = defaultdict(set)
                    for s in keys:
                        active[len(s)].add(s)
                for n in tables if mode in ("all", "membership") else [rng.choice(list(tables))]:
                    require(old.selected(original, n) == new.selected(state, n))
                    work.charge("select", 1)
                    if mode == "membership" and seen.get(n) != active[n]:
                        seen[n] = active[n]
                        for s in tables[n].words + [bytes([k])*n for k in (0, 128, 255)]:
                            p, q = c.c_uint(), c.c_uint()
                            prior = old.measured(original, s, n, c.byref(p))
                            result = new.measured(state, s, n, c.byref(q))
                            require(prior == result and p.value == q.value and result & 1 == (s in keys))
                            work.charge("cases", 1)
                            work.charge("probes", result // 2)
                            work.charge("candidates", p.value)
            fields = ["misses", "inputs", "products", "additions", "comparisons"]
            results[mode] = dict(work) | dict(zip(fields, cells, strict=True))
        return len(state), results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new directory for index.c and flags.json")
    args = parser.parse_args()
    construction, generation, selection = Work(), Work(), Work()
    flags, pairs, stable, tables, models, menus = pinned(construction)
    proof = optimize(models, menus, construction, START)
    eager, _, arrays, _, _ = compile_index(
        tables, models, menus, len(flags), proof["origin"], generation)
    src, size, dependencies_by_length = compile_lazy(
        len(flags), tables, models, menus, arrays, selection)
    state, replay = verify(src, eager, dependencies_by_length, tables, pairs, stable)
    print(json.dumps(dict(immutable=size, state=state, cached=len(dependencies_by_length),
                          sha256=sha256(src.encode()).hexdigest(), construction=construction,
                          eager=sha256(eager.encode()).hexdigest(), generation=generation,
                          selection=selection, replay=replay), sort_keys=True))
    if args.output:
        args.output.mkdir()
        (args.output / "index.c").write_text(src)
        (args.output / "flags.json").write_text(json.dumps(flags, indent=2) + "\n")


if __name__ == "__main__":
    main()
