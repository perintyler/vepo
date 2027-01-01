"""Find a shortest principal edit word or count all directed edit distances."""

import argparse
import json
from pathlib import Path

from atomic_groups import Groups, union
from future_queries import compile_sources
from ideal_index import Ideals
from line_edits import read_snapshot
from order_blocks import Work
from products import bits
from reset_cut import distribution


def replay(groups, source, actions):
    for i in actions:
        if not 1 <= abs(i) <= len(groups.ids):
            raise ValueError("unknown group")
        b = 1 << (abs(i) - 1)
        if i > 0:
            source |= groups.pred[b] | b
        else:
            source &= ~(groups.succ[b] | b)
    return source


def shortest(groups, source, target, mask, work):
    """Match the masked target. Unobserved triggers remain available."""
    index = Ideals(groups, work)
    for state in (source, target):
        if not 0 <= state <= groups.universe or index.down(state) != state:
            raise ValueError("expected a legal state")
    if not 0 <= mask <= groups.universe:
        raise ValueError("unknown goal bit")

    ones = mask & target
    zeros = mask & ~target
    positive = sum(b for b in bits(ones) if not groups.succ[b] & ones)
    negative = sum(b for b in bits(zeros) if not groups.pred[b] & zeros)
    wrong = (source ^ target) & (positive | negative)

    def fixes(active):
        return tuple(b.bit_length() if b & positive else -b.bit_length() for b in bits(active))

    # Only actions capable of two correct writes can improve direct repairs.
    effects = {}
    for b in groups.pred:
        for action, row, good, bad in (
            (b.bit_length(), b | groups.pred[b], positive, negative),
            (-b.bit_length(), b | groups.succ[b], negative, positive),
        ):
            work.charge("actions", 1)
            if (row & good).bit_count() >= 2:
                effects.setdefault((row & good, row & bad), action)
    moves = []
    for (right, damage), i in effects.items():
        work.charge("dominance", len(effects))
        if not any((r, d) != (right, damage) and not right & ~r and not d & ~damage
                   for r, d in effects):
            moves.append((right, damage, i))

    memo = {}

    def search(active):
        if active not in memo:
            work.charge("residuals", 1, 200_000)
            result = fixes(active & wrong)
            work.charge("branches", len(moves))
            for right, damage, i in moves:
                # Last action before the trailing singleton repairs.
                if (right & active).bit_count() < 2:
                    continue
                if 1 + (damage & active).bit_count() >= len(result):
                    continue
                before = search(active & ~(right | damage))
                word = before + (i,) + fixes(active & damage)
                if len(word) < len(result):
                    result = word
            memo[active] = result
        return memo[active]

    word = search(positive | negative)
    if (replay(groups, source, word) ^ target) & mask:
        raise ArithmeticError("failed goal replay")
    return word


def run(old, new, start=0, goal=None, names=None, histogram=False):
    work = Work()
    result = dict(work=work)
    if names is None:
        groups = Groups.compile(old, new)
    else:
        queries, result["parser"] = compile_sources(old, new)
        groups = queries.a
        result["query_work"] = queries.work
        if not set(names) <= queries.roots.keys() or len(set(names)) != len(names):
            raise ValueError("unknown or repeated spelling")
        batch = union(queries.roots[name] for name in names)
    index = Ideals(groups, work)
    domain = groups.universe
    size = index.size(domain)
    result.update(groups=len(groups.ids), legal=size)
    if goal is None:
        goal = size - 1
    source = index.select(domain, start)
    target = index.select(domain, goal)
    mask = domain if names is None else queries.observe(target, batch)[0]
    word = shortest(groups, source, target, mask, work)
    final = replay(groups, source, word)
    if names is not None and queries.observe(final, batch) != (mask, mask & target):
        raise ArithmeticError("syntax answer mismatch")
    result.update(start=start, goal=goal, names=names, required_mask=mask,
                  actions=word, length=len(word), reached=index.rank(domain, final))
    if histogram:
        counts, cut = distribution(groups.pred, work)
        if counts.get(0) != size or sum(counts.values()) != size * size:
            raise ArithmeticError("invalid distance distribution")
        result.update(whole_state_counts=counts, cut=cut)
    return result


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = json.loads(Path(__file__).with_name("order_pairs.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", choices=pairs, required=True)
    parser.add_argument("--start", type=int, default=0, help="zero-based source rank")
    parser.add_argument("--goal", type=int, help="target rank, default newest")
    parser.add_argument("--names", nargs="*", help="match these syntax answers only")
    parser.add_argument("--histogram", action="store_true", help="all whole-state lengths")
    args = parser.parse_args(argv)
    refs = pairs[args.pair]
    result = run(*map(read_snapshot, refs), args.start, args.goal, args.names, args.histogram)
    print(json.dumps(dict(pair=args.pair, refs=refs, **result), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
