"""Join frozen check windows to existing PR diff metadata only."""
from pathlib import Path
import json,collections as c,statistics as st
from datetime import datetime
d=Path(__file__).resolve().parent
def load(path):return json.loads(path.read_text())
def dt(x):return datetime.fromisoformat(x.replace('Z','+00:00'))
data=load(d.parent/'2026-12-16-three-rounds/frames.json')
frames=data['frames']
checks=load(d/'checks.json')
roots={r['id']:r for r in load(d.parent/'2026-12-16-26126-bugbot/roots.json')}
assert len(frames)==len(checks)==57 and {f['sha'] for f in frames}==set(checks)
cs=[r for v in checks.values() for r in v]
assert len({r['id'] for r in cs})==len(cs) and all(r['status']=='completed' for r in cs)
results=[]
for id,i,k in data['targets']:
    key=str(k)
    f=frames[i]
    t=roots[id]
    assert f['sha']==t['rev']
    m=[r for r in checks[t['rev']] if r['started_at']<=t['time']<=r['completed_at']]
    assert len(m)==1 and m[0]['conclusion']=='failure'
    run=m[0]
    before=[(j,r) for j,old in enumerate(frames[:i]) for r in checks[old['sha']] if r['completed_at']<run['started_at'] and r['conclusion'] in ('failure','success')]
    same=[(j,r) for j,r in before if frames[j]['files'].get(key)==f['files'][key]]
    ok=[(j,r) for j,r in same if r['conclusion']=='success']
    related={str(a if b==k else b) for a,b in data['refs']+data['pairs'] if k in (a,b)}
    full=[(j,r) for j,r in ok if all(frames[j]['files'].get(k2)==f['files'].get(k2) for k2 in related)]
    results.append(dict(id=id,run=run['id'],prior_matching_checks=len(same),prior_matching_successes=len(ok),
        last_match_success=ok[-1][1]['id'] if ok else None,linked_paths=len(related),
        known_neighbor_match=bool(related and full),same_as_previous=bool(before and before[-1] in same)))
durations={k:[int((dt(x['completed_at'])-dt(x['started_at'])).total_seconds()) for x in cs if x['conclusion']==k] for k in ('success','failure','neutral')}
u={r['run'] for r in results}
stats=dict(heads_with_checks=sum(bool(v) for v in checks.values()),nonneutral_heads=sum(any(x['conclusion']!='neutral' for x in v) for v in checks.values()),finding_checks=len(u),checks={k:len(v) for k,v in durations.items()},
 median_seconds={k:st.median(v) for k,v in durations.items()},mixed_heads=[k for k,v in checks.items() if {'success','failure'}<={x['conclusion'] for x in v}],
 same_as_previous=sum(r['same_as_previous'] for r in results),earlier_matching=sum(bool(r['prior_matching_checks']) for r in results),earlier_success=sum(bool(r['prior_matching_successes']) for r in results),earlier_success_and_neighbors=sum(r['known_neighbor_match'] for r in results),max_previous=max(r['prior_matching_checks'] for r in results),max_success=max(r['prior_matching_successes'] for r in results))
print(stats)
print([(r['id'],r['prior_matching_successes'],r['last_match_success']) for r in results if r['prior_matching_successes']])
(d/'summary.json').write_text(json.dumps(dict(stats=stats,rows=results),indent=1)+'\n')
