"""Integration test for disk writes, real sync hook handlers, MCP edits and telemetry."""
import json, os, re, subprocess, tempfile, uuid, shutil
from pathlib import Path
from probe import call
root=Path(__file__).resolve().parents[1]
base=json.loads((root/'BASELINE.json').read_text())['baseline']
ref='vfr-probe-'+uuid.uuid4().hex[:14]
out=root/'Operations'/'Tests'/'sync'/ref
out.mkdir(parents=True)
env=dict(os.environ,VEPO_DATA_DIR=str(out/'work'),VEPO_TRACE_LOG='',VEPO_BIN=shutil.which('vepo'))
def run(*cmd,cwd=None,input=None,check=True,child_env=None):
    return subprocess.run(cmd,cwd=cwd,env=env if child_env is None else child_env,input=input,text=True,capture_output=True,timeout=45,check=check).stdout
def v(*args): return run('vepo',*args)
hooks=json.loads((Path.home()/'.codex/hooks.json').read_text())['hooks']
print('Probe',ref,flush=True)
def read(name):return json.loads(v('read',ref,name,'--json'))
def checkpoint(name,kind='PostToolUse',tool='shell'):
    matched=any(re.search(h.get('matcher','.*'),tool) and
                any(i.get('command')=='vepo slot sync --from-hook' for i in h['hooks'])
                for h in hooks[kind])
    if matched:
        run('vepo','slot','sync','--from-hook',input=json.dumps(dict(cwd=str(path),hook_event_name=kind,tool_name=tool)))
    else:
        v('slot','sync',ref)
    saved=read(name)
    assert saved['content']==(path/name).read_text()
    assert saved['delta_id']==json.loads(v('op','log','--ref',ref,'-l','1','--json'))[0]['new_delta_id']
    print(kind,tool,'handler replay' if matched else 'explicit sync required','OK',flush=True)
own=False
v('fork',base,ref)
try:
    slot=json.loads(v('slot','create',ref,'--json'))
    assert slot['delta']==ref and not slot['reused']
    own=True
    path=Path(slot['path'])
    env.update(slot['env'])
    os.chdir(path)
    run('/bin/sh','-c','echo shell > probe-shell.txt')
    checkpoint('probe-shell.txt')
    if shutil.which('apply_patch'):
        run('apply_patch',input='*** Begin Patch\n*** Add File: probe-patch.txt\n+patched\n*** End Patch\n')
        checkpoint('probe-patch.txt',tool='apply_patch')
    run('python3.13','-c','open("probe-code.txt","w").write("nested")')
    checkpoint('probe-code.txt',tool='exec')
    guard=read('probe-code.txt')['delta_id']
    changes=dict(delta=ref,expected_delta_id=guard,edits=[dict(path='probe-mcp.txt',content='saved',expected_digest='<missing>')])
    call('vepo_batch_edit',changes,env)
    assert read('probe-mcp.txt')['content']=='saved'
    v('slot','sync',ref)
    assert Path('probe-mcp.txt').read_text()=='saved'
    try: call('vepo_batch_edit',changes,env)
    except RuntimeError as err:
        assert 'stale' in str(err).lower(),err
    else: raise AssertionError('stale edit was accepted')
    print('MCP guarded save, projection and stale guard OK',flush=True)
    Path('probe-end.txt').write_text('recover')
    checkpoint('probe-end.txt','SessionEnd')
    def events():
        return [json.loads(line) for p in (out/'work/events').glob('*.jsonl')
                for line in p.read_text().splitlines()]

    def rg_bypasses():
        return sum(i['kind']=='slot_bypass' and i['surface']=='rg_shim' for i in events())

    with tempfile.TemporaryDirectory() as outside, tempfile.TemporaryDirectory() as tools:
        run('vepo','-C',str(Path.home()/'repos/vepo'),'read',ref,'vepo.toml',cwd=outside)
        # Codex can prepend its own ripgrep. Exercise the checked-in build regardless of PATH.
        shim = Path(tools)/'rg'
        shim.symlink_to(Path(env['VEPO_BIN']).resolve(strict=True))
        (Path(outside)/'probe.txt').write_text('rg bypass control\n')
        rg_env = dict(env)
        for key in ('VEPO_NO_RG_SHIM', 'VEPO_NO_SHIM', 'VEPO_NO_HOOKS', 'RIPGREP_CONFIG_PATH'):
            rg_env.pop(key, None)
        before = rg_bypasses()
        assert run(shim,'--files',cwd=outside,child_env=dict(rg_env,VEPO_NO_RG_SHIM='1')) == 'probe.txt\n'
        assert rg_bypasses() == before, 'disabled shim emitted a bypass'
        assert run(shim,'--files',cwd=outside,child_env=rg_env) == 'probe.txt\n'
        assert rg_bypasses() == before+1, 'pinned shim did not emit exactly one bypass'
    run('vepo','read',ref,'expected-missing-path',check=False)
    items=events()
    links=[i for i in items if i['kind']=='slot_bypass']
    print('Native bypass surfaces',[i['surface'] for i in links])
    assert any(i['surface']=='cli' and any(c.get('command')=='read' and c['op_id']==i.get('parent_op_id') for c in items) for i in links)
    assert any(i.get('outcome')=='not_found' for i in items)
    assert any(i.get('tool')=='vepo_batch_edit' for i in items)
    print('Attribution probe OK')
finally:
    os.chdir(root)
    for k in ("VEPO_SLOT_DIR","VEPO_LEASE_SOCK","VEPO_DELTA"):env.pop(k,None)
    repo=str(Path.home()/'repos/vepo')
    try:
        if own:run('vepo','-C',repo,'slot','remove',ref)
        if run('vepo','-C',repo,'slot','path',ref,check=False).strip():
            raise RuntimeError('Unconfirmed slot ownership. Inspect '+ref)
        run('vepo','-C',repo,'drop',ref)
    except Exception:
        print('Recovery needed for scratch ref',ref)
        raise
