"""Offline demonstration using only the recorded Git and GitHub metadata."""
from datetime import datetime
import json
from pathlib import Path

root = Path(__file__).resolve().parent
record = json.loads((root/'evidence.json').read_text())
comments = json.loads((root/'anchors.json').read_text())
start = record['start']
print('Dec 9, 2026 UTC | #26126 and its proposed split #26519')
print(f"Start    {start['same']}/{start['shared']} common paths already identical. "
      f"{start['shared']-start['same']} differ.")
times = [[datetime.fromisoformat(t.replace('Z','+00:00')) for _,t in x['triggers']] for x in comments.values()]
assert len(times[0]) == len(times[1]) == 6
print('Requests 6 pairs of Bugbot requests. Spacing in seconds',
      [abs(int((a-b).total_seconds())) for a,b in zip(*times)])
print('Split       Large       Identical transitions   Large-only paths in this pair')
for r in record['pairs']:
    print(f"{r['foundation'][:10]}  {r['large'][:10]}   "
          f"{sum(x['exact'] for x in r['touches'])}/{len(r['touches'])}"
          f"{len(r['large_extra_paths']):24d}")
print(f"Of {record['offers']} potential file reuses, {record['confirmed']} actually recur.")
print(f"At {record['cutoff'][:10]}, ask whether #26519 needs the race fix too.")
for p,e in record['transfer']['entries'].items():
    print('  ',Path(p).name, 'same before' if e['target']==e['before'] else 'different before',
          '| Git conflict' if p in record['transfer']['conflicts'] else '| Git clean')
print('Keep the pair pending. Ask for a test with a real competing insert.')
print('Later evidence | #26519 closed unmerged with both original files.')
print('Control | Dec 4, #26126 only')
m = record['moving']
print(f"{m['all_edits']} changes, {len(m['focus'])} branch edits and {len(m['overlap'])} overlaps. "
      f"The next finding was outside all ten, in {Path(m['unchanged_path']).name}.")
