"""Minimize transient Rust lookup overlays plus whole-file switches along a path."""

import argparse
import json

from atomic_groups import union
from closure import Work as Flow, _cut
from line_edits import read_snapshot
from order_blocks import Work
from overlay_menu import Overlay, bill
from products import bits


def _components(groups, remaining):
    while remaining:
        part = remaining & -remaining
        todo = part
        while todo:
            b = todo & -todo
            todo ^= b
            new = (groups.pred[b] | groups.succ[b]) & remaining & ~part
            part |= new
            todo |= new
        yield part
        remaining ^= part


def _suffix(groups, part, root, rows, weight, work):
    """Optimize one rooted component. Return None if the sign proof fails."""
    limit = 2 * sum(weight[b] for b in bits(part))
    letters = []
    for row in rows:
        positive, negative = root, 0
        gain = row[root.bit_length() - 1]
        for b in bits(part ^ root):
            value = row[b.bit_length() - 1]
            if not value:
                continue
            if abs(value) <= limit:
                return None
            if value > 0:
                gain += value
                positive |= b | (groups.pred[b] & part)
            elif groups.succ[b] & part:
                return None
            else:
                negative |= b
        letters.append((positive, negative, gain))

    def cost(mask):
        work.charge("charged_bits", mask.bit_count())
        return sum(weight[b] for b in bits(mask))

    # Each state describes the current on-run, or zero after a reset.
    # Only the initial run has a free choice at the first directive of each bit.
    scores = {(0, False): 0}
    history = []
    seen = 0
    for t, (positive, negative, gain) in enumerate(letters):
        incoming = {}
        work.charge("offers", 2 * len(scores))
        for state, value in scores.items():
            x, initial = state
            key = (0, False)
            off = value - cost(x)
            if key not in incoming or off > incoming[key][0]:
                incoming[key] = off, state

            y = (x | positive) & ~negative
            free = initial or t == 0
            key = (y, free)
            changed = x ^ y
            on = value + gain - cost(changed & seen if free else changed)
            if key not in incoming or on > incoming[key][0]:
                incoming[key] = on, state
        seen |= positive | negative
        if len(incoming) > part.bit_count() + 2:
            raise ArithmeticError("suffix chain invariant")
        work["peak_layer"] = max(work["peak_layer"], len(incoming))
        scores = {key: v for key, (v, _) in incoming.items()}
        history.append({key: link for key, (_, link) in incoming.items()})

    state = max(scores, key=scores.get)
    best = scores[state]
    path = []
    for links in reversed(history):
        path.append(state[0])
        state = links[state]
    path.reverse()

    # Fill every leading unconstrained bit from its first forced value.
    stop = next((t for t, x in enumerate(path) if not x), len(path))
    x = 0
    for p, q, _ in reversed(letters[:stop]):
        x = (x | p) & ~q
    for t, (p, q, _) in enumerate(letters[:stop]):
        x = (x | p) & ~q
        path[t] = x
    return best, path


def _temporal_cut(groups, part, rows, weight, flow):
    blocks = list(bits(part))
    index = {b: i for i, b in enumerate(blocks)}
    d, n = len(blocks), len(rows)
    edges = n * sum((groups.pred[b] & part).bit_count() for b in blocks)
    pairs = (n - 1) * sum(bool(weight[b]) for b in blocks)
    if edges + 3 * pairs + n * d > 60_000:
        raise OverflowError("temporal graph limit")
    gains = [row[b.bit_length() - 1] for row in rows for b in blocks]
    rules = [(-t*d - index[b] - 1, t*d + index[j] + 1)
             for t in range(n) for b in blocks for j in bits(groups.pred[b] & part)]
    for t in range(1, n):
        for b in blocks:
            price = weight[b]
            if price:
                # Reward the conjunction to charge price * |x - y|.
                i = t*d + index[b]
                gains[i] -= price
                gains[i-d] -= price
                gains.append(2 * price)
                rules.extend([(-len(gains), i + 1), (-len(gains), i - d + 1)])
    value, mask, _, pending = _cut(gains, rules, 0, 0, flow)
    if pending:
        raise ArithmeticError("unresolved implications")
    path = [sum(b for i, b in enumerate(blocks) if mask >> (t*d + i) & 1)
            for t in range(n)]
    return value, path


def solve(groups, rows, fee, work):
    """Maximize integer gains minus changes, given one row per service."""
    if type(fee) is not int or fee < 0 or not 1 <= len(rows) <= 128:
        raise ValueError("expected 1 to 128 services and a nonnegative integer fee")
    if any(len(r) != len(groups.ids) or any(type(v) is not int for v in r) for r in rows):
        raise ValueError("expected one integer per block")
    work.charge("entries", len(rows) * len(groups.ids))
    weights = {1 << i: fee * block.bit_count() for i, block in enumerate(groups.units)}
    # Pin never-harmful ideals on. Intersect the rest with the prerequisites
    # of all potentially useful blocks. Both operations remove disagreements.
    bad = sum(1 << i for i in groups.ids if any(r[i] < 0 for r in rows))
    keep = sum(b for b in weights if not (b | groups.pred[b]) & bad)
    useful = union(b | groups.pred[b] for b in weights
                   if any(r[b.bit_length() - 1] > 0 for r in rows))
    free = useful & ~keep
    plan = [keep] * len(rows)
    value = sum(r[b.bit_length() - 1] for r in rows for b in bits(keep))
    flow = Flow()
    for part in _components(groups, free):
        root = next((b for b in bits(part) if not part & ~(b | groups.succ[b])), 0)
        result = _suffix(groups, part, root, rows, weights, work) if root else None
        if result is None:
            result = _temporal_cut(groups, part, rows, weights, flow)
        else:
            work["suffix_components"] += 1
        gain, path = result
        value += gain
        plan = [x | y for x, y in zip(plan, path, strict=True)]
    work["free_blocks"] = free.bit_count()
    work["cut_components"] = flow.subproblems
    work["arc_visits"] = flow.arc_visits
    if any(groups.pred[b] & ~x for x in plan for b in bits(x)):
        raise ArithmeticError("invalid prerequisite")
    direct = sum(r[b.bit_length() - 1] for r, x in zip(rows, plan) for b in bits(x))
    direct -= sum(weights[b] for x, y in zip(plan, plan[1:]) for b in bits(x ^ y))
    if direct != value:
        raise ArithmeticError("path value mismatch")
    return value, plan


def schedule(service, batches, fee):
    """Return a verified optimal recipe for batches of supported spellings."""
    if not 1 <= len(batches) <= 128:
        raise ValueError("expected 1 to 128 batches")
    work = Work()
    masks, rows = [], []
    old = 0
    for names in batches:
        wanted = set(names)
        if isinstance(names, str) or len(names) != len(wanted) or not wanted <= service.roots.keys():
            raise ValueError("expected distinct supported names within each batch")
        mask = sum(1 << i for i, name in enumerate(service.roots) if name in wanted)
        masks.append(mask)
        old += bill(service.terms, mask, 0)
        row = [0] * len(service.groups.ids)
        work.charge("prices", len(service.terms))
        for a, b, c, y in service.terms:
            if y:
                row[y.bit_length() - 1] += c * (bool(a & mask) - bool(b & mask))
        rows.append(row)
    gain, plan = solve(service.groups, rows, fee, work)
    steps = []
    previous = None
    for mask, x in zip(masks, plan, strict=True):
        files = service.check_base(x)
        changed = 0 if previous is None else (previous ^ files).bit_count()
        previous = files
        arms = {p: 2 if mask & (b if x & y else a) else int(bool(x & y))
                for p, (a, b, _, y) in zip(service.paths, service.terms, strict=True)}
        seen = service.verify(mask, arms)
        steps.append(dict(base=hex(x), roots=service.names(mask), changed=changed,
                          newer=[service.groups.paths[b.bit_length() - 1] for b in bits(files)],
                          overlay=[p for p in service.paths if arms[p] == 2],
                          overlay_bytes=bill(service.terms, mask, x), reached=seen.bit_count()))
    total = sum(s["overlay_bytes"] + fee * s["changed"] for s in steps)
    if total != old - gain:
        raise ArithmeticError("inconsistent overlay cost")
    return dict(total=total, fee=fee, steps=steps, work=work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("old", "new", "target"):
        parser.add_argument(key)
    parser.add_argument("--batch", action="append", nargs="*", required=True)
    parser.add_argument("--fee", type=int, required=True)
    args = parser.parse_args()
    refs = [args.old, args.new, args.target]
    service = Overlay(*(read_snapshot(ref) for ref in refs))
    output = schedule(service, args.batch, args.fee)
    print(json.dumps(dict(refs=refs, parser=service.parser, service_work=service.work,
                          **output), sort_keys=True))


if __name__ == "__main__":
    main()
