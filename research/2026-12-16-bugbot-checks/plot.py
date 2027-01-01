from pathlib import Path
import json
here=Path(__file__).resolve().parent
a=here.parent/'2026-12-16-three-rounds'
data=json.loads((a/'frames.json').read_text())
oracle=json.loads((a/'oracle.json').read_text())
checks=json.loads((here/'checks.json').read_text())
rows=json.loads((here/'summary.json').read_text())['rows']
counts={c['id']:c['conclusion'] for v in checks.values() for c in v}
assert len(rows)==43 and len(data['frames'])==57
for o in oracle.values():
    for k,(n,plan) in o['max_by_rounds'].items():
        assert n==sum(bool(set(w)&set(plan)) for w in o['windows'].values())
    cert=[set(o['windows'][i]) for i in o['certificate']]
    assert len(cert)==o['minimum_rounds'] and sum(map(len,cert))==len(set.union(*cert))
    assert all(set(w)&set(o['plan']) for w in o['windows'].values())
payload=dict(frames=[[f['sha'][:9],f['time'][:16]] for f in data['frames']],rows=[[r['id'],r['prior_matching_successes']] for r in rows],oracle=oracle)
page=(here/'template.html').read_text()
(here/'windows.html').write_text(page.replace('__DATA__',json.dumps(payload)))
