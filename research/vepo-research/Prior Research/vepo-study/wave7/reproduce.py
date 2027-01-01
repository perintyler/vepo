"""Run the offline record in a disposable environment on CPython 3.13."""
from policies import *
import workflow,grade,decisions,bounds,verify_pairs,exhaustive,validate_ledger
from unittest.mock import patch
if not __debug__:raise ValueError('enable assertions')
for manifest in ('protocol.sha','held.sha','local.sha'):
    for line in (base/manifest).read_text().splitlines():
        sha,path=line.split(None,1)
        assert digest((base/path).read_bytes())==sha
for k in ('one','two','final'):
    rec=load(base/(k+'.pin.json'))
    result=rec['syntax']['results'][0]
    assert result['status']=='clean' and result['delta_id']==rec['revision']
    assert rec['seed']==(root/'context.id').read_text().strip()
    assert sorted(row['path']for row in result['files'])==sorted(f for f in rec['files']if f.endswith('.py'))
    scored=grade.grade(k)
    assert not scored['issues'] and scored['n']>=14
    if k!='final':
        assert scored['n']==load(base/'grades.json')[k]['n']
        u=load(base/'usage.json')['v7'+k]['usage']
        assert u['total_tokens']<=300000 and u['total_tokens']-u['cached_input_tokens']<=24000
        assert sum(p.stat().st_size for p in (base/k).glob('*.py'))<=12000
assert (root/'diagnosis.id').read_text().strip()==rec['revision']
sp.run([sys.executable,'-B','-m','unittest','discover','-s',str(base/'final')],check=True)
exhaustive.main()
sys.path.insert(0,str(root/'wave6/final'))
import context_edit as editor
for filename,src,dst in [('improve',base/'one',base/'final'),('repair',w/'final',base/'repair')]:
    record=load(base/(filename+'.json'))
    packet=record['packet']
    if filename=='repair':
        assert record['pin']==(root/'ledger.id').read_text().strip()
        assert packet['pin']==(root/'maintenance.id').read_text().strip()
    else:assert packet['pin']==load(base/'one.pin.json')['revision']
    with patch.object(editor,'read',side_effect=lambda pin,path:(src/Path(path).name).read_text()),patch.object(editor,'_guards',return_value=packet['guards']):
        for change in editor.prepare(packet,record['requests']):
            assert change['content']==(dst/Path(change['path']).name).read_text()
def reduced(m):
    if isinstance(m,list):return list(map(reduced,m))
    if isinstance(m,dict):return {k:reduced(v)for k,v in m.items() if k not in ('cpu','rss')}
    return m
for c in modules:
    m=load(base/(c+'.json'))
    src,meta=inventory(c)
    assert meta==m['meta'] and {name:digest(raw)for name,raw in common(c).items()}==m['common']
    edges=[r['vs']for r in m['pairs']if r['status']=='hit']
    obs=load(base/(c+'.probes.json'))
    assert set(obs['probes'])==set(itertools.chain(*edges))
    if '--records-only' not in sys.argv:
        assert reduced(matrix(c))==reduced(m),c
        for v,expected in obs['probes'].items():
            assert reduced(run(c,src,[v]))==reduced(expected),v
    env=decisions.instrument('one')
    assert compare(edges,obs['probes'],env['choose'])==obs['results']
    assert compare(edges,obs['probes'],choose,16)==load(base/(c+'.full.json'))
    assert workflow.replay(c)==load(base/(c+'.workflow.json'))
    if '--full-solvers' in sys.argv:
        for k in ('one','two'):assert decisions.record(k,edges)==load(base/'decisions.json')[c][k]
    values=load(base/'decisions.json')[c]
    assert len({(r['action'],r['value'])for r in values.values()})==1
    assert decisions.record('final',edges)==values['final']
    print(c,'replayed',len(m['pairs']),'pairs and',len(obs['probes']),'probes',flush=True)
assert bounds.calculate()==load(base/'bounds.json')
assert {k:v[0]for k,v in verify_pairs.original().items()}=={k:v[0]for k,v in load(base/'adjudicated.json').items()}
validate_ledger.suite(True)
validate_ledger.suite()
print('Verified revisions, scheduling, evidence bindings, offline edits and ledger fixes.')

import stress,local,ablate
assert stress.score()==load(base/'stress.json')
assert local.check()==load(base/'local.json')
assert ablate.experiment()==load(base/'ablation.json')
print('Verified gate reductions, ablations and synthetic graph controls.')
