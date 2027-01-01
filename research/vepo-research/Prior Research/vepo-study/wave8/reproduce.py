"""Offline, CPython 3.13. This executes archived agent code, use isolation."""
from analysis import *
from unittest.mock import patch
import integration
def clean(data):
    if isinstance(data,list):return [clean(r)for r in data]
    if isinstance(data,dict):return {k:clean(v)for k,v in data.items()if k not in ('cpu','rss','details')}
    return data
def check():
    if not __debug__:raise ValueError('assertions required')
    for m in (['protocol.sha']if replicate else ['protocol.sha','held.sha']):
        for line in (base/m).read_text().splitlines():
            h,p=line.split(None,1)
            assert sha((base/p).read_bytes())==h,p
    for k in authors:
        u=load('usage')[('v8x'if replicate else 'v8')+k.lower()]
        assert u['model']=='gpt-6.2-sol'and u['usage']['total_tokens']==u['db_total']
    for c in mods:
        bundle=read(base/'brief'/(c+'.json'))
        assert bundle['pin']==seed
        with patch.object(editor,'_guards',return_value=bundle['guards']),patch.object(editor,'read',side_effect=lambda pin,p:(common/'base'/Path(p).name).read_text()):
            editor._validate(bundle)
    assert compute()==load('results')
    assert clean(pool_tests())==clean(load('pool'))
    if '--short'not in sys.argv:assert clean(integration.run())==clean(load('integration'))
    print('Verified',base.name,'author scores, coverage, pins and portfolios',flush=True)
def product():
    import validate
    import clockcase
    assert clean(clockcase.demonstrate())==clean(load('counterexample'))
    assert clean(clockcase.deterministic_filter())==clean(load('filter'))
    assert clean(clockcase.checked())==clean(load('clock-13'))
    record=load('product')
    packet=record['packet']
    assert packet['pin']==seed and record['pin']==(root/'boundaries.id').read_text().strip()
    with patch.object(editor,'_guards',return_value=packet['guards']),patch.object(editor,'read',side_effect=lambda pin,p:(base/'base'/Path(p).name).read_text()):
        for row in editor.prepare(packet,record['requests']):
            assert (base/'final'/Path(row['path']).name).read_text()==row['content']
            assert record['files'][row['path']]['sha']==sha(row['content'].encode())
    full=validate.full()
    assert clean(full)==clean(load('validation-13'))and good(full['groups']['full'])
    detections=validate.mutation_checks()
    assert clean(detections)==clean(load('detection'))
    for n,res in detections.items():
        r=res['groups'][n]
        assert r['n'] and (r['errors'] or r['failures']) and not r['skips']
    if '--short'not in sys.argv:assert clean(validate.historical())==clean(load('historical'))
    print('Verified fault witnesses, integrated tests and detection on',len(detections),'surviving faults',flush=True)
if __name__=='__main__':
    check()
    if not replicate:
        product()
        sp.run([sys.executable,'-B',str(base/'reproduce.py'),*sys.argv[1:]],env=dict(os.environ,STUDY_REPLICATE='1'),check=True)
if __name__=='__main__' and not replicate:
    import recall
    for line in (recall.directory/'protocol.sha').read_text().splitlines():
        h,p=line.split(None,1)
        assert sha((recall.directory/p).read_bytes())==h
    assert clean(recall.replay())==clean(recall.fetch('checks13'))
    assert recall.calculate()==recall.fetch('results')
    print('Replayed incident reminder treatment and controls.')
    import clockcase
    clock=load('clock')
    assert clock['pin']==(root/'clockcase.id').read_text().strip()
    with patch.object(editor,'_guards',return_value=clock['packet']['guards']),patch.object(editor,'read',side_effect=lambda pin,p:(base/'final'/Path(p).name).read_text()):
        row,=editor.prepare(clock['packet'],clock['requests'])
        assert row['content']==(base/'clock/test_queue_bench.py').read_text()
    sp.run([sys.executable,'-B','-m','unittest','discover','-s',str(base/'notes')],env=dict(os.environ,PYTHONPATH=str(root/'wave6/final')),check=True)
    import advice
    advisory=load('advice')
    assert advisory['note']['text']+(base/'memory/packets/b').read_text()==(base/'memory/packets/a').read_text()
    assert advisory['results']['changed']['observations']==[]
    assert advisory['results']['unrelated']['observations']==advisory['results']['origin']['observations']
