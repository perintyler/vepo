"""Emit the native index for all certified observation budgets."""

import argparse
from collections import defaultdict
from contextlib import contextmanager
import ctypes as c
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

from file_index import Policy, catalog, render_runtime
from joint_plan import choose, pinned, SCALE
from joint_profile import models
from spelling_cost import Work, bits
from spelling_files import assemble
from spelling_program import emit
from spelling_source import require


def schedules(gains, roots, curve):
    """Retain a rule until its flag or first positions change."""
    out = defaultdict(list)
    for k, (target, pool) in enumerate(curve):
        total, plan = choose(gains, roots, pool)
        require(total == target and len(pool) <= k)
        for n, rule in plan.items():
            if not out[n] or out[n][-1][1] != rule:
                out[n].append((k, rule))
    return out


def branches(rule):
    flag, low, high = rule
    if flag is None:
        require(low == high)
        yield 0, 0, low
    else:
        yield 1 << flag, 0, low
        yield 1 << flag, 1 << flag, high


def cases(model, j, bit, value):
    """Fix an observed flag, including when it is outside the provider scope."""
    for byte, scope, _, masks in model.details[j]:
        groups = defaultdict(list)
        for x, d in masks.items():
            if bit & scope and x & bit != value:
                continue
            groups[d].append(x | value)
        yield byte, scope, groups


def train(model, keys, rows, scope, assignments, work):
    """Populate a temporary scalar policy for this particular observation."""
    table = model.table
    table.policy = {}
    if not keys or not rows:
        return Fraction(0)
    weights = {}
    for b in bits(rows):
        row = model.weights[b]
        mass = (row[0] + sum(row.values())) * len(assignments)
        work.charge("dot", len(assignments) * scope.bit_count() + len(row))
        for i in bits(scope):
            if i in row:
                mass += row[i] * (2 * sum(bool(x & i) for x in assignments) - len(assignments))
        require(mass >= 0)
        weights[b] = mass

    def solve(state):
        if state not in table.policy:
            options = model.choices(state)
            work.charge("train", len(options))
            cost, j = min((sum(solve(y) for y in children), j) for j, children in options)
            table.policy[state] = cost + sum(weights[b] for b in bits(state[1])), j
        return table.policy[state][0]

    return Fraction(solve((keys, rows)), 2 << scope.bit_count())


def compile_budget(pairs, stable, values, base, gains, roots, curve, work):
    count = len(pairs)
    require(0 < count <= 255 and 0 < len(curve) <= count + 1)
    by_length = {m.table.n: m for m in models(pairs, stable, values, work)}
    tables = {n: m.table for n, m in by_length.items()}
    plan = schedules(gains, roots, curve)
    require(tables and tables.keys() == plan.keys())
    arrays = defaultdict(list)
    policy = Policy(work)
    words = catalog(arrays, tables, by_length)
    expected = [Fraction(0) for _ in curve]
    for n in range(max(tables) + 1):
        arrays["roots"].append(len(arrays["start"]))
        if n not in tables:
            continue
        t, model = tables[n], by_length[n]
        for u, (start, rule) in enumerate(plan[n]):
            flag = rule[0]
            require(flag is None or 0 <= flag < count)
            arrays["start"].append(start)
            arrays["feature"].append(count if flag is None else flag)
            arrays["branch"].append(len(arrays["rootpos"]))
            price = model.mandatory()
            for bit, value, j in branches(rule):
                require(0 <= j < n)
                arrays["rootpos"].append(j)
                arrays["first"].append(len(arrays["label"]))
                free = ((1 << n) - 1) ^ (1 << j)
                for byte, scope, groups in cases(model, j, bit, value):
                    part = t.columns[j][byte]
                    arrays["label"].append(byte)
                    arrays["posting"].append(len(arrays["member"]))
                    arrays["member"].extend(i for i, b in enumerate(words[n]) if b & part)
                    codes = {}
                    for d, xs in groups.items():
                        rows = t.sample & part & ~d
                        price += train(model, d, rows, scope | bit, xs, work)
                        q = policy.build(t, d, rows, free)
                        policy.verify(t, d, rows, free, q)
                        for x in xs:
                            codes[x & ~bit] = q
                    require(len(codes) == 1 << (scope & ~bit).bit_count())
                    arrays["program"].append(policy.dispatch(scope & ~bit, codes))
            stop = plan[n][u+1][0] if u+1 < len(plan[n]) else len(curve)
            for k in range(start, stop):
                expected[k] += price
    require(expected == [base - Fraction(z, SCALE) for z, _ in curve])
    arrays["roots"].append(len(arrays["start"]))
    arrays["first"].append(len(arrays["label"]))
    arrays["posting"].append(len(arrays["member"]))
    policy.finish(arrays)
    for name in ("literal", "nextid", "flag", "lo", "hi", "testbyte"):
        arrays.setdefault(name, [])
    limit = max(map(len, words.values()))
    runtime = render_runtime("budget_index.h", limit, count=count)
    source, size = emit(arrays, runtime=runtime)
    return source, size, by_length, plan, expected


@contextmanager
def native(source):
    """Compile a trusted generated C11 index and load its common interface."""
    with TemporaryDirectory() as folder:
        path = Path(folder) / "index.c"
        lib = path.with_suffix(".so")
        path.write_text(source)
        options = ["-dynamiclib"] if sys.platform == "darwin" else ["-shared", "-fPIC"]
        subprocess.run(["cc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Werror",
                        *options, path, "-o", lib], check=True)
        f = c.CDLL(str(lib))
        f.size_state.restype = c.c_size_t
        f.init.argtypes = [c.c_void_p]
        f.init.restype = None
        f.toggle.argtypes = f.selected.argtypes = [c.c_void_p, c.c_uint]
        f.lookup.argtypes = [c.c_void_p, c.c_char_p, c.c_size_t]
        f.measured.argtypes = [*f.lookup.argtypes, c.POINTER(c.c_uint)]
        yield f


def verify(source, pairs, stable, by_length, plan, expected, work):
    with native(source) as f:
        f.select_budget.argtypes = [c.c_void_p, c.c_uint]
        state = c.create_string_buffer(f.size_state())
        f.init(state)
        mask = 0
        count = len(pairs)
        require(f.lookup(state, b"", 0) == 0 and f.toggle(state, count) == -1)
        require(f.select_budget(state, count + 1) == -1)

        def move(x, k):
            nonlocal mask
            for b in bits(x ^ mask):
                require(f.toggle(state, b.bit_length()-1) == 0)
                work.charge("toggles", 1)
            require(f.select_budget(state, k) == 0)
            mask = x

        def lookup(word, yes):
            raw = f.lookup(state, word, len(word))
            require(raw & 1 == yes and 0 <= raw // 2 <= len(word))
            work.charge("cases", 1)
            if yes:
                require(raw // 2 == len(word))
            return raw // 2

        # Integrate C probe counts over every relevant class assignment.
        check = [Fraction(0) for _ in expected]
        for n, model in by_length.items():
            t = model.table
            for u, (start, rule) in enumerate(plan[n]):
                cost = model.mandatory()
                for bit, value, j in branches(rule):
                    for byte, scope, groups in cases(model, j, bit, value):
                        seen = scope | bit
                        part = t.columns[j][byte]
                        for d, xs in groups.items():
                            if not d:
                                continue
                            for x in xs:
                                move(x, start)
                                require(f.selected(state, n) == j)
                                for i in bits(d):
                                    lookup(t.words[i.bit_length()-1], True)
                                for i in bits(part & t.sample & ~d):
                                    probes = lookup(t.words[i.bit_length()-1], False)
                                    row = model.weights[i]
                                    work.charge("sum", len(row))
                                    mass = sum(a * (2 if not h or h & x else 0 if h & seen else 1)
                                               for h, a in row.items())
                                    require(probes >= 2)
                                    cost += Fraction((probes-1)*mass, 2 << seen.bit_count())
                stop = plan[n][u+1][0] if u+1 < len(plan[n]) else len(check)
                for k in range(start, stop):
                    check[k] += cost
        require(check == expected)

        rng = Random(510)
        for k in [*range(len(expected)), count]:
            for x in (0, (1 << count)-1, rng.getrandbits(count)):
                move(x, k)
                keys = assemble(pairs, stable, x)
                lengths = set(map(len, keys))
                for n, model in by_length.items():
                    flag, j0, j1 = next(rule for i, rule in reversed(plan[n]) if i <= k)
                    j = j1 if flag is not None and x >> flag & 1 else j0
                    require(f.selected(state, n) == (j if n in lengths else -1))
                    for s in model.table.words + [bytes([b])*n for b in (0, 128, 255)]:
                        require((lookup(s, s in keys) == 0) == (n not in lengths))
                lookup(b"ax", b"ax" in keys)
        return len(state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new directory for index.c and flags.json")
    args = parser.parse_args()
    construction, generation, replay = Work(), Work(), Work()
    flags, pairs, stable, values, base, gains, roots, curve = pinned(construction)
    src, size, by_length, plan, expected = compile_budget(
        pairs, stable, values, base, gains, roots, curve, generation)
    state = verify(src, pairs, stable, by_length, plan, expected, replay)
    print(json.dumps(dict(immutable=size, state=state, expected=list(map(str, expected)),
                          sha256=sha256(src.encode()).hexdigest(), construction=construction,
                          generation=generation, replay=replay), sort_keys=True))
    if args.output:
        args.output.mkdir()
        (args.output / "index.c").write_text(src)
        (args.output / "flags.json").write_text(json.dumps(flags, indent=2) + "\n")


if __name__ == "__main__":
    main()
