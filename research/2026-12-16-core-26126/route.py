"""Match historical root comment IDs to final paths. No comment text, network or checkout needed."""
import collections,json
from pathlib import Path
d=Path(__file__).resolve().parent
rows=next(r[4] for r in json.loads((d.parent/'2026-12-16-workflow-problems/evidence.json').read_text()) if r[:2]==['core',26126])
paths=dict(json.loads((d/'comment-paths.json').read_text()))
owner={p['path']:p['owners'] for p in json.loads((d/'plan.json').read_text())['paths']}
assert len(rows)==len(paths)==len(set(x[0] for x in rows))==43 and len(set(x[2] for x in rows))==28
data=[dict(id=i,revision=rev,path=paths[i],units=owner.get(paths[i],[])) for i,review,rev,date in rows]
byunit=collections.Counter('+'.join(r['units']) or 'unknown' for r in data)
print('Routes by final path',byunit)
print('Candidate units per finding',collections.Counter(len(r['units']) for r in data))
print('Unmatched historical paths',set(r['path'] for r in data if not r['units']))
(d/'routing.json').write_text(json.dumps(data,indent=2)+'\n')
byrev=collections.defaultdict(set)
revs=collections.defaultdict(set)
for row in data:
    assert len(row['units'])==1
    unit=row['units'][0]
    byrev[row['revision']].add(unit)
    revs[unit].add(row['revision'])
assert collections.Counter(map(len,byrev.values()))=={1:17,2:10,3:1}
assert len(revs)==11 and min(map(len,revs.values()))==2
print('Distinct affected revisions per unit',{k:len(v) for k,v in revs.items()})
