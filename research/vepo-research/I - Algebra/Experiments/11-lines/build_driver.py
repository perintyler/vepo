from pathlib import Path

root=Path(__file__).resolve().parent
source=(root/'trace.py').read_text()
engine=(root/'engine.py').read_text()
alg=(root/'interval.py').read_text()
parts=['''"""Replay line scheduling on the pinned Git history. Requires Python 3.13."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import pairwise
import json
import subprocess

from git_replay import TIP, changes, git
from guards import prefixes
from line_order import END, START, File, Hunk
''',
source[source.index('def lines'):source.index('def reconstruct')],
alg[alg.index('def reach'):alg.index('def visible')],
source[source.index('def load'):source.index('def main')],
engine[engine.index('def packets'):engine.index('def main')]]
parts[3]=parts[3].replace("    print('source',len(paths),len(regular),len(opaque),dict(counts),'unique bytes',67108864-budget,flush=True)\n    return len(ids), paths, regular, opaque", """    counts['unique_bytes'] = 67108864-budget
    return ids, paths, regular, opaque, counts""")
i=parts[3].index("    print('edges pairs height")
j=parts[3].index("def serial",i)
parts[3]=parts[3][:i]+'''    return closure, rank, dict(edges=len(edges), ordered_pairs=len(closure),
                               height=max(depth), width=width)


'''+parts[3][j:]
parts.append('''
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--context', type=int, choices=(1, 3), default=3)
    parser.add_argument('--schedule', action='store_true', help='include ordered commit IDs')
    args = parser.parse_args()
    if not __debug__:
        parser.error('replay requires assertions enabled')

    ids, paths, regular, opaque, costs = load()
    n = len(ids)
    base, _, baseline = metrics(n, serial(paths))
    edges = serial(opaque)
    amount = Counter()
    calls = {p: packets(v, args.context, edges, amount) for p, v in regular.items()}
    closure, rank, compiled = metrics(n, edges)
    assert closure <= base
    for p, versions in regular.items():
        replay(versions, calls[p], rank)
    assert all(rank[i] < rank[j] for i, j in serial(opaque))

    result = dict(tip=TIP, commits=n, context=args.context, whole_file=baseline,
                  guarded_lines=compiled, line_paths=len(regular),
                  serial_paths=len(opaque), recorded_versions=sum(map(len, regular.values())),
                  input=costs, adjacency_operations=amount)
    if args.schedule:
        result['schedule'] = [ids[j] for j in sorted(rank, key=rank.get)]
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
''')
(root/'git_line_order.py').write_text('\n\n'.join(p.rstrip() for p in parts)+'\n')
