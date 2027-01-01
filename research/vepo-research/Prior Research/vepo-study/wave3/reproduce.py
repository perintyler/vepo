"""Run from the extracted research archive. Executes submitted Python programs."""
from analyze import metrics,read,base,names,hashlib,sys,sp,json
from grade import run
from concurrent.futures import ThreadPoolExecutor
if not __debug__:raise SystemExit('Assertions required')
for file in ['protocol.sha','validators.sha']:
    for line in (base/file).read_text().splitlines():
        digest,name=line.split('  ')
        assert hashlib.sha256((base/name).read_bytes()).hexdigest()==digest,name
def check(script):
    return sp.check_output([sys.executable,'-B',script],cwd=base)
for k in names:
    for p in (base/'code'/k).glob('*.py'):
        q=(base/'scored'/k/(('helper_'+k+'.py') if p.name=='helper.py' else p.name))
        assert q.read_bytes()==p.read_bytes().replace(b'from helper import',('from helper_'+k+' import').encode())
assert (base/'frontier.py').read_bytes()==(base/'product/frontier.py').read_bytes()==(base.parent/'meter/shared/frontier.py').read_bytes()
with ThreadPoolExecutor(3) as pool:
    jobs={k:pool.submit(run,k)for k in names}
    for script in ('test_decisions','check_oracle','test_queries','check_partition'):
        print(check('product/'+script+'.py').decode().strip())
    assert json.loads(check('exercise.py'))==read('transfer')
    assert json.loads(check('work.py'))==read('work')
    for k,j in jobs.items():assert j.result()[0]==read('grades')[k][0]
summary,graph=metrics()
assert summary==read('results') and graph==read('incidence')
assert summary['selected']=='graph1'
from teams import teams,members
import tempfile
from pathlib import Path
pins={x['tag']:x['deltas'][0] for x in read('batch')}
receipts=read('receipts')
assert set(receipts)==set(teams)|set(names)
for k,record in receipts.items():
    assert record['pin']==pins[k]
    group=members(k) if k in teams else [k]
    with tempfile.TemporaryDirectory() as d:
        paths=[p for name in group for p in (base/'scored'/name).glob('*.py')]
        if names[group[0]][0]=='graph':paths.append(base/'frontier.py')
        assert len(paths)==len(record['files'])
        for p in paths:
            data=p.read_bytes()
            assert record['files'][p.name]==dict(sha=hashlib.sha256(data).hexdigest(),bytes=len(data),executable=False)
            (Path(d)/p.name).write_bytes(data)
        if k in teams:
            # No fallback to the study directory for missing helper modules.
            (Path(d)/'run.py').write_bytes((base/'run.py').read_bytes())
            (Path(d)/'validator').mkdir()
            for p in (base/'validator').glob('*.py'):(Path(d)/'validator'/p.name).write_bytes(p.read_bytes())
            got=json.loads(sp.check_output([sys.executable,'-B','run.py','.'],cwd=d,stderr=sp.PIPE))
            assert got=={l:g for name in group for l,g in read('grades')[name][0].items()}
print('All 32 submissions, four exact integrations, 401 cases, compiled queries, partition oracle, verification and usage checks passed.')
