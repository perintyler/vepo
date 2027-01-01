"""Generate a private, self-contained review view from structural metadata only."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
plan=json.loads((root/'plan.json').read_text())
groups=['label','table','base account','ingest empty','aws workspace region','writer','provider mount share sync','connect','deploy']
groups=[g.split() for g in groups]
units=plan['slices']
assert [s['id'] for s in units]==sum(groups,[])
assert len(plan['paths'])==176 and len({p['path'] for p in plan['paths']})==176
assert {i for s in units for i in s['files']}==set(range(176))
for k,n in [('add',10668),('delete',1053)]:
    assert sum(s[k] for s in units)==sum(s[k] for s in plan['paths'])==n
seen=set()
for unit in units:
    assert set(unit['needs']) <= seen
    assert set(unit['files'])=={i for i,p in enumerate(plan['paths']) if unit['id'] in p['owners']}
    seen.add(unit['id'])
evidence=json.loads((root/'evidence.json').read_text())
assert evidence['order']==[s['id'] for s in units]
assert evidence['recipient_keyword_required_supplied'][evidence['provider_only_tree']]==[True,False]
for b,ref in [('base','head'),('parent','landed')]:
    t=evidence['trials'][plan[b]]
    assert t['target']==plan[ref] and t['tip_alone_rejected']
    assert t['git_paths']==t['git_patch']==t['expected_tree']
    for key,seq in [('canonical','order'),('alternate','alternate')]:
        assert t[key][evidence[seq][-1]]==t['expected_tree']
routing=json.loads((root/'routing.json').read_text())
assert len(routing)==43 and all(r['id'].isdigit() and len(r['units'])==1 for r in routing)
assert len({r['revision'] for r in routing})==28
assert len({r['units'][0] for r in routing})==11
data=json.dumps(dict(plan,groups=groups,routing=routing),ensure_ascii=False).replace('<',r'\u003c')
page=(root/'view.template').read_text().replace('__DATA__',data)
(root/'explorer.html').write_text(page)
