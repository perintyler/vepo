from collections import Counter
from pathlib import Path
import json, re, sys

if not __debug__: raise RuntimeError
lines = Path(sys.argv[1]).read_text().splitlines()
rows = [json.loads(line) for line in lines if line.startswith('{')]
fields = ('read', 'compose', 'op', 'file_requests', 'syntax', 'verified_files', 'bound_targets')
coverage, negatives, totals, prefixes, conflicts = Counter(), {}, {}, {}, {}
for r in rows:
    n, a, b, o = (r[k] for k in ('n', 'arm', 'bad', 'observed'))
    masks = [e['mask'] for e in r['trace']]
    labels = [e['faulty'] for e in r['trace']]
    assert all(0 < m < 1 << n and (n != 6 or not (m & 7 and m & 56)) for m in masks)
    assert labels == [m & b for m in masks]
    assert all(re.fullmatch('[0-9a-f]{64}', e['delta']) for e in r['trace'])
    files = sum(m.bit_count() for m in masks)
    composed = sum(m.bit_count() > 1 for m in masks)
    derived = (n + files, composed, composed, files, len(masks), files, len(masks))
    assert set(r['counts']) <= set(fields)
    assert tuple(r['counts'].get(k, 0) for k in fields) == derived
    if b.bit_count() > 1:
        negatives[n, a, b] = o
        continue
    coverage[n, a, b] += 1
    assert o == b
    totals.setdefault((n, a), Counter()).update(dict(zip(fields, derived)))
    candidates = [0, *(1 << i for i in range(n))]
    if a != 'named':
        assert [c for c in candidates if [bool(c & m) for m in masks] == list(map(bool, labels))] == [b]
    else:
        assert [c for c in candidates if [c & m for m in masks] == labels] == [b]
    for i in range(len(masks) + 1):
        key = (n, a, tuple(zip(masks[:i], map(bool, labels[:i]))))
        nxt = masks[i] if i < len(masks) else None
        seen = prefixes.setdefault(key, set())
        seen.add((nxt, o if nxt is None else None))
        if len(seen) > 1:
            conflicts[key] = seen
assert coverage == Counter({(n, a, b): 1 for n in (4, 6) for a in ('named','adaptive','fixed')
                            for b in [0, *(1 << i for i in range(n))]})
assert conflicts and all(k[1] == 'named' and all(v[0] is None for v in values) for k, values in conflicts.items())
assert negatives == {(6,'named',9):9, (6,'adaptive',9):1, (4,'named',9):9}
for n, a in totals:
    subset = [r for r in rows if (r['n'], r['arm']) == (n, a) and r['bad'].bit_count() <= 1]
    pairs = [(r['counts']['bound_targets'], r['counts']['file_requests']) for r in subset]
    low, high, total = (tuple(map(f,zip(*pairs))) for f in (min,max,sum))
    assert f'summary {n} {a} {len(subset)} targets/files {low} {high} sum {total}' in lines
    print(n, a, tuple(totals[n, a][k] for k in fields))
print('events', sum(len(r['trace']) for r in rows), 'matched rows', sum(coverage.values()))
print('OR conflicts', conflicts)
print('negatives', negatives)
print('reported', lines[-1])
