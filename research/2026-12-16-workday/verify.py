"""Check archived files without invoking any benchmark or test workload."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parent
graph = root / 'graph'
digest = sha256((root/'harness/interaction_bench.py').read_bytes()).hexdigest()
def study(name):
    output = json.loads((graph/f'{name}.json').read_text())
    assert output['script'] == digest and not output['guard']['noisy']
    return output[name]

controlled = study('controlled')
rows = controlled['rows']
assert len(set(tuple(sorted(row['pair'])) for row in rows)) == len(rows) == 66
assert controlled['labels'] == Counter(row['label'] for row in rows) == dict(clean=51, conflict=1, preexisting=11, interaction=3)
for key, expected in [('bindings', (7,3)), ('imports', (11,3)), ('files', (2,0)), ('names', (2,0))]:
    flagged = [r for r in rows if r['label'] != 'conflict' and r['signals'][key]]
    assert (len(flagged),sum(r['label']=='interaction' for r in flagged))==expected
history = study('history')
merges = [r for repo in history.values() for r in repo]
assert Counter((r['merge'],r['label']) for r in merges)=={('exact','clean'):5,('conflict','unknown'):7}
for batch,count in [(rows,520), (merges,96)]:
    assert sum(len(view) for r in batch for view in r.get('views',[]))==count
    for r in batch:
        if r['label'] in ('interaction','clean'):
            assert len(r['views'])==4 and all(len(v)==2 and v[0]==v[1] for v in r['views'])
            assert len({v[0]['tests'] for v in r['views']})==1
            assert [v[0]['status'] for v in r['views']]==['pass']*3+['fail' if r['label']=='interaction' else 'pass']
print('Graph archives checked, 520 constructed and 96 historical invocations')
run_counts = Counter()
for folder in ('linux','mac'):
    hashes = set()
    for path in (root/folder).glob('*.jsonl'):
        if 'smoke' in path.name:
            continue
        for line in path.read_text().splitlines():
            row = json.loads(line)
            hashes.add(row['binary'])
            assert row['vepo'].endswith('(6b09f9c, clean)')
            assert not row.get('failure') and not row['guard']['noisy']
            if row['method'] in ('retained','sparse','recycled'):
                assert row['monitor'] in ('watchman','builtin')
            current = {}
            width = min(row['n'],2)
            for step in row['prime'] + row['steps']:
                lane = step['task'] % width
                assert step['same'] == (current.get(lane)==step['task'])
                current[lane] = step['task']
            run_counts[folder]+=1
    assert len(hashes)==1
assert not json.loads((root/'excluded.json').read_text())
with (root/'summary.csv').open() as f:
    table = list(csv.DictReader(f))
    for name,num in run_counts.items():
        assert num == sum(int(r['runs']) for r in table if r['machine']==name)
print('Workday archive counts',dict(run_counts),len(table),'summary rows')
for path in root.rglob('*.md'):
    for href in re.findall(r'\]\(([^)]+)\)',path.read_text()):
        if '://' not in href:
            assert (path.parent / href).exists(), (path,href)
print('Local Markdown links checked')
