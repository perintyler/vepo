"""Match fresh embedded digests before comparing cached curves by exact identity."""
from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

from caller_propagation import PAY
from cost600 import read
from discover_callers import LearnedSelector
from order_blocks import Work
from reduce610 import loop
from resfix585 import cached
from verify598 import zero


def main():
    p, donor, clauses, _, all_ids, ix, _ = cached()
    p.a.source = set(ix.reference)
    p.a.gates = {}
    old, new = [{j for j in all_ids if r.target[j]} for r in donor]
    data = SimpleNamespace(problem=p, clauses=clauses, newer=new, older=old)
    for name in ("old", "new"):
        model = LearnedSelector(data, name)
        log = json.loads(Path(__file__).with_name(name+"-stage.log").read_bytes())
        assert model.inputs == log["domain"] and model.mapping == log["selector"]
        if name == "old":
            ids, dag, _, base, payment, weights, _ = loop()
            prices = Counter()
            for j, u in payment.items():
                prices[u] += weights[j]
        else:
            _, ids, dag, base, prices, _ = read()
        assert model.inputs == ids
        translation = [0, 1]
        for i, lo, hi in dag.nodes[2:]:
            translation.append(model.dag.make(i, translation[lo], translation[hi]))
        diff = Counter({1: model.base - base})
        for j, u in model.roots.items():
            if j >= PAY:
                diff[u] += model.weights[j-PAY]
        for u, a in prices.items():
            diff[translation[u]] -= a
        work = Work()
        assert zero(model.dag, diff, work)
        print("equal", name, len(ids), len(diff), dict(work))


if __name__ == "__main__":
    main()
