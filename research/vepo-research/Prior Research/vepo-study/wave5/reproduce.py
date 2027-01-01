"""Use CPython 3.13 with assertions. Runs archived agent code in child processes."""
from analysis import *
from projection import experiment,signature
if not __debug__ or sys.version_info[:2]!=(3,13):
    raise SystemExit('Reproduce the original interpreter-dependent outcomes with CPython 3.13 and assertions enabled.')
for name in ['protocol.sha','held.sha']:
    for line in (base/name).read_text().splitlines():
        h,f=line.split('  ')
        assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h,f
summary,graph=metrics()
assert summary==read('results') and graph==read('incidence')
full=alljobs()
prior=read('grades')
assert set(full)==set(prior)
for k,(results,_) in full.items():
    for label,r in results.items():
        assert signature(r)==signature(prior[k][0][label]),(k,label,r,prior[k][0][label])
small=experiment()
for model,record in small.items():
    old=read('projection')[model]
    assert record['omit_load_errors']==old['omit_load_errors']
    for k,row in record['projected'].items():
        assert row['inputs']==old['projected'][k]['inputs']
        assert json.loads(json.dumps(row['rows']))==old['projected'][k]['rows']
print(base.name, 'matched 41 isolated checks and 28 projected groups, bound sources, scores and acquisition reports')
if (base/'final').is_dir():
    from recovery_test import replay
    for k,pair in replay().items():
        for a,b in zip(pair,read('recovered')[k],strict=True):
            assert (a['held'],a['own'])==(b['held'],b['own'])
    sp.run([sys.executable,'-B',base/'validate.py'],check=True)
if (base/'costs.json').exists():
    from costs import costs
    assert costs()==read('costs')
