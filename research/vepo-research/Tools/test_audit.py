"""Negative controls using only synthetic session metadata."""
import os, shutil, sys, tempfile, uuid, json, subprocess
from pathlib import Path
from binding import register,validate,write
from usage import summary,roles
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
    fixture=Path(t)
    root=fixture/'Operations'
    a,b=str(uuid.uuid4()),str(uuid.uuid4())
    ref=roles['algebra']['ref']
    p=root/'Runs/algebra/test'
    p.mkdir(parents=True)
    register(root,p,'algebra',ref,a)
    validate(root,'algebra',ref,a)
    for args in [('director',ref,a),('algebra',ref,b),('algebra','other',a)]:
        try:validate(root,*args)
        except SystemExit:pass
        else:raise AssertionError('wrong thread accepted')
    try:register(root,p,'director',roles['director']['ref'],a)
    except SystemExit:pass
    else:raise AssertionError('cross-role rebinding accepted')
    # Test the launcher guard without taking a real role's session lock.
    tools=fixture/'Tools'
    tools.mkdir()
    for name in ('session.py', 'binding.py'):
        shutil.copyfile(r/'Tools'/name, tools/name)
    program=fixture/'Algebra'
    program.mkdir()
    (program/'PROMPT.txt').write_text('/goal Synthetic audit for '+ref+'\n')
    (fixture/'BASELINE.json').write_text(json.dumps(dict(programs={
        'algebra':dict(directory=program.name,ref=ref),
    })))
    wrong=subprocess.run([sys.executable,'-B',tools/'session.py','algebra','--resume',b],
                         env=dict(os.environ,VEPO_BIN=str(fixture/'unused-vepo')),
                         capture_output=True,text=True)
    assert wrong.returncode and 'Resume blocked' in wrong.stderr
    print('PASS role, ref and UUID guards')
    (p/'verified.json').write_text('{')
    event=dict(schema=1,time='2026-12-19T02:20:00Z',build=dict(sha='abc',dirty=False))
    for folder in ['work','lifecycle']:(p/folder/'events').mkdir(parents=True)
    (p/'lifecycle/events/mock.jsonl').write_text(json.dumps(dict(event,kind='save'))+'\n')
    result=summary('algebra',p)
    assert not result['last'] and result['last_lifecycle'] and 'invalid receipt' in result['alerts']
    assert 'no CLI work observed' in result['alerts'] and 'no MCP work observed' in result['alerts']
    event['time']='2026-12-19T02:00:00Z'
    (p/'work/events/mock.jsonl').write_text('\n'.join([json.dumps(dict(event,kind='command',command='read')),json.dumps(dict(event,kind='slot_bypass',surface='cli')),json.dumps(dict(event,kind='slot_bypass')),'{']))
    result=summary('algebra',p)
    assert result['counts']['unreadable']==2 and result['bypasses']=={'cli/unlinked':1}
    assert result['last']==event['time']
    print('PASS malformed records, independent channel alerts, unlinked bypass and lifecycle separation')
