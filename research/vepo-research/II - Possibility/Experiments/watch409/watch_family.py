"""Synthesize optimal slash-field membership probes for two pinned corpora."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
import re
import sys

from line_edits import read_snapshot
from visit_route import REFS
from watch_tree import Budget, certify, lower, require


DIGESTS = (
    "6731e7d501fd4f27ccbc919c13b63bd9d5841c205881f1ce1248884bfbf5b45a",
    "1bf9687bb88e193e38f9c20400950401304c6af681ab53bb5b7b6ad08f5522b9",
)
NAMES = (
    ".vepo-skeleton-ready", ".vepo-slot-dirty", ".vepo-slot-applied",
    ".vepo-slot-dep-key", ".vepo-slot-cookie", ".vepo-slot-exchange",
    ".vepo-slot-meta", ".vepo-slot-btrfs", ".vepo-slot-intent-added",
    ".vepo-slot-quarantined", ".git", ".vepo", "node_modules", "target",
    ".build", ".wrangler", ".astro", ".terraform", "DerivedData", "tmp", "log",
)
SPLIT = 0x67FFFFFFFFE2222622223


def corpus(version):
    files = read_snapshot(REFS[version])
    pairs = sorted((p, sha256(b).hexdigest()) for p, b in files.items())
    require(sha256(json.dumps(pairs).encode()).hexdigest() == DIGESTS[version])
    return Counter(m[1] for b in files.values()
                   for m in re.finditer(rb'"([a-zA-Z0-9_./-]{1,192})"', b))


def submasks(s):
    x = s
    while x:
        yield x
        x = (x - 1) & s
    yield 0


def factors(names, inputs, work):
    """Yield local dictionaries, surviving samples and full scope costs."""
    require(len(set(names)) == len(names) <= 21)
    labels = defaultdict(dict)
    for i, name in enumerate(names):
        require(name and "/" not in name and name.isascii())
        for role in range(4):
            labels[role, len(name)][name.encode()] = 1 << (4*i + 1 + role)
    occurrences = defaultdict(Counter)
    for path, weight in inputs.items():
        require(type(weight) is int and weight > 0)
        fields = path.split(b"/")
        prefix = 0
        for i, field in enumerate(fields):
            role = 0 if len(fields) == 1 else 1 if i == 0 else 2 if i+1 == len(fields) else 3
            k = role, len(field)
            if k in labels:
                occurrences[k][field, prefix] += weight
                prefix |= labels[k].get(field, 0)
    for k, bits in sorted(labels.items()):
        local = sum(bits.values())
        rows = occurrences[k]
        scope = local
        for s, prefix in rows:
            scope |= prefix
        work["width"] = max(work["width"], scope.bit_count())
        work["rows"] += 1 << scope.bit_count()
        if work["rows"] > 200_000:
            raise OverflowError("factor rows")
        work.charge("occurrences", len(rows) << scope.bit_count())
        for on in submasks(local):
            if not on:
                continue
            words = tuple(s for s, bit in bits.items() if bit & on)
            group = []
            for context in submasks(scope ^ local):
                sample = Counter()
                for (s, prefix), weight in rows.items():
                    if not prefix & (context | on):
                        sample[s] += weight
                group.append((context, sample, lower(words, sample, work)))
            yield k, local, on, words, scope, group


def choices(words, group, hints, work):
    slices = defaultdict(list)
    for row in group:
        slices[row[0] & hints].append(row)
    trees = {}
    for x, rows in slices.items():
        tree = certify(words, rows, work)
        if tree is None:
            return None
        trees[x] = tree
    return trees


def minimum(words, group, mask, work):
    indices = [i for i in range(mask.bit_length()) if mask >> i & 1]
    for size in range(len(indices) + 1):
        winners = {}
        for subset in combinations(indices, size):
            hints = sum(1 << i for i in subset)
            trees = choices(words, group, hints, work)
            if trees is not None:
                winners[hints] = trees
        if winners:
            return winners
    raise ValueError("no certificate")


def synthesize(names, inputs):
    work = Budget()
    plans = defaultdict(list)
    conflicts = []
    union = 0
    for k, local, on, words, scope, group in factors(names, inputs, work):
        for x, _, z in group:
            work["total"] += z << (4*len(names)+1-scope.bit_count())
            if (SPLIT & scope) == (x | on):
                work["split"] += z
        winners = minimum(words, group, scope ^ local, work)
        h = next(iter(winners))
        if h:
            conflicts.append((words, group, set(winners)))
        union |= h
        plans[k].append((local, on, h, winners[h]))
        work["trees"] += len(winners[h])
    # A largest minimum already forces at least k positions. If k+1 are used,
    # rule out each size-k possibility for that group on the other conflicts.
    if conflicts:
        _, _, candidates = max(conflicts, key=lambda c: next(iter(c[2])).bit_count())
        if union.bit_count() > next(iter(candidates)).bit_count():
            for q in sorted(candidates):
                require(q.bit_count()+1 == union.bit_count())
                require(any(choices(w, g, q, work) is None for w, g, _ in conflicts))
    work["hints"] = [i for i in range(union.bit_length()) if union >> i & 1]
    work["conflicts"] = len(conflicts)
    return plans, dict(work)


def rust(plans):
    """Lower structurally checked trees to an acyclic integer table."""
    nodes = {}
    lines = []

    def intern(tree):
        if tree is True:
            return 0
        i, children = tree
        item = i, tuple((byte, intern(child)) for byte, child in children.items())
        if item not in nodes:
            nodes[item] = 1 + len(nodes)
        return nodes[item]

    for (role, size), choices_at_key in plans.items():
        lines.append(f"            ({role}, {size}) => {{")
        for local, on, hints, trees in choices_at_key:
            for ctx, tree in sorted(trees.items()):
                node = intern(tree)
                lines.append(f"                if p & {local | hints} == {on | ctx} "
                             f"{{ {node} }} else")
        lines.append("                { continue }")
        lines.append("            }")
    states = ["    (0, &[]),"]
    for index, transitions in nodes:
        pairs = ", ".join(f"({b},{v})" for b, v in transitions)
        states.append(f"    ({index}, &[{pairs}]),")
    program = """// Generated by watch_family.py. Return (match, membership byte probes).
static NODES: &[(usize, &[(u8, usize)])] = &[
@STATES@
];

pub fn watch(path: &[u8], p: u128) -> (bool, usize) {
    assert!(p >> 85 == 0);
    if path.is_empty() { return (p & 1 != 0, 0) }
    let mut fields = path.split(|&b| b == b'/').peekable();
    let mut probes = 0;
    let mut start = true;
    while let Some(s) = fields.next() {
        let role = match (start, fields.peek().is_some()) {
            (true, false) => 0, (true, true) => 1,
            (false, false) => 2, (false, true) => 3,
        };
        start = false;
        let mut node: usize = match (role, s.len()) {
@CASES@
            _ => continue,
        };
        loop {
            if node == 0 { return (true, probes) }
            let (column, edges) = NODES[node];
            let byte = s[column];
            probes += 1;
            match edges.iter().find(|&&(b, _)| b == byte) {
                Some(&(_, next)) => node = next,
                None => break,
            }
        }
    }
    (false, probes)
}
"""
    return program.replace("@STATES@", "\n".join(states)).replace("@CASES@", "\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--older", action="store_true")
    parser.add_argument("--rust", action="store_true", help="emit source to stdout")
    args = parser.parse_args()
    version = 0 if args.older else 1
    plans, stats = synthesize(NAMES, corpus(version))
    program = rust(plans)
    stats["revision"] = REFS[version]
    stats["rust_sha256"] = sha256(program.encode()).hexdigest()
    print(json.dumps(stats, sort_keys=True), file=sys.stderr if args.rust else sys.stdout)
    if args.rust:
        sys.stdout.write(program)


if __name__ == "__main__":
    main()
