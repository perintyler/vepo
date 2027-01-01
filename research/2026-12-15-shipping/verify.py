"""Verify recorded trials. Run with python3 -B verify.py from this directory."""
from pathlib import Path
import json,statistics
where=Path(__file__).resolve().parent
def records(name):
    return list(map(json.loads,(where/(name+'.jsonl')).read_text().splitlines()))
for label in ('mac-index','cloud-index','compat'):
    cases=records(label)
    assert len(cases)==18
    assert len({(r['case'],r['no_capture']) for r in cases})==18
    for r in cases:
        assert r['refuse']==(r['case'] not in ['clean','dirty','private_commit'])
        assert all(r[k] for k in ('index_ok','head_ok','host_ok','clean','work_ok'))
        assert r['would_commit']==['b.txt']
        if r['refuse']: assert r['a_preserved'] and not r['same_dir']
    print(label,len(cases),'passed')
for label,expected in [('deps-before','alpha'),('deps-after','host')]:
    rows=records(label)
    assert len(rows)==2
    assert all(r['reused'] and r['beta']==r['host_after']==expected for r in rows)
    print(label,[r['beta'] for r in rows])
vue=records('vue')
assert len(vue)==3 and all(not r['errors'] and len(r['checks'])==19 and r['package_dirs']==11 and r['same_directory'] and not r['dependency_marker_retained'] and not r['pnpm_shared'] for r in vue)
assert not json.loads((where/'vue.json').read_text())['guard']['noisy']
assert not json.loads((where/'renew.json').read_text())['noisy']
print('Vue',len(vue),'passed')
for op in ('refresh','repair'):
    times=[r['ms'] for r in records('renew') if r['verified'] and r['method']==op]
    assert len(times)==3
    print(op,statistics.median(times),min(times),max(times))
    row,=[r for r in records('alias') if r['method']==op]
    assert row['seed_unchanged']==row['late_write_isolated']==(op=='refresh')

jobs=json.loads((where/'ci.json').read_text())
assert len(jobs)==9 and all(j['started_at'] and j['completed_at'] for j in jobs)
assert all(j['conclusion']=='success' for j in jobs if j['head_sha'].startswith(('62349bc','1b2c56b')))
ci=records('ci-test-results')
assert len(ci)==2665 and len(records('test-results'))==849
assert all(x['reported_utc'].endswith('Z') for x in ci)
assert [x['outcome'] for x in ci if 'writable_modules_keep' in x['test']]==['ok','FAILED','ok','ok']
print('CI history and named test counts verified')
