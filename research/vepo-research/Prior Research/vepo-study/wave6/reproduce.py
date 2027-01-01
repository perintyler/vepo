"""Offline replay. Executes archived Python submissions. Use an isolated environment."""
from analysis import *
import challenge,grade,prior,transfer,tempfile,os
if not __debug__:raise RuntimeError('enable assertions')
for manifest in ['protocol.sha','held.sha']:
    for line in (base/manifest).read_text().splitlines():
        sha,p=line.split(None,1)
        assert hashlib.sha256((base/p).read_bytes()).hexdigest()==sha,p
scores,edges=metrics()
assert scores==read('results') and edges==read('incidence')
assert challenge.probe()==read('counterexamples')
def summary(g):
    return {k:{p:(x['n'],x['bad']) for p,x in rows.items()}for k,(rows,_) in g.items()}
assert summary(grade.run_all())==summary(read('grades'))
assert prior.offline()==read('prior')
record=read('transfer')
assert transfer.measure()==record['measures']
assert sum(len(transfer.patches(p)) for p in transfer.targets)==record['edits']==23
assert record['op'][0]['old_delta_id']==record['root']==transfer.control
assert record['op'][0]['new_delta_id']==record['revision']
assert 'STALE_READ' in record['atomic_failure'] and 'edit[3]' in record['atomic_failure']
winner=scores['selected']
with tempfile.TemporaryDirectory()as tmp:
    env=dict(os.environ,PYTHONPATH=str(base/'final'))
    for c,m in zip('ABCD',['focus','windows','edits','anchors']):
        src=base/'submissions'/who(winner,c)
        for pre in ('','test_','held_'):
            p=(base/'held' if pre=='held_'else src)/(pre+c+'.py')
            s=p.read_text().replace('from '+c+' import','from '+m+' import')
            if pre=='held_':(Path(tmp)/p.name).write_text(s)
            else:assert s==(base/'final'/(pre+m+'.py')).read_text()
    sp.run([sys.executable,'-B','-m','unittest','discover','-p','held_*.py'],cwd=tmp,env=env,check=True)
sp.run([sys.executable,'-B','-m','unittest','discover','-s',str(base/'final')],check=True)
print('Replayed protocol, individual submissions, held checks, blind challenges, object graph, transfer and editor tests.')
import cross
pairs,_=cross.cross()
assert pairs==read('cross')['data'] and cross.analyze(pairs)==read('cross')['summary']
print('Replayed 64 author-test pairings.')
from diagnose import explanations
assert explanations()==read('explanations')
