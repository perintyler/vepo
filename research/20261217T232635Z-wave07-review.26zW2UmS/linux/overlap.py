from pathlib import Path
import os,sys,time,json,subprocess as sp,sqlite3,signal,datetime
def event(*args):
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),*args,flush=True)
vepo=str(Path.home()/'repo/target/debug/vepo')
fixture=Path.home()/sys.argv[1]
fixture.mkdir()
os.chdir(fixture)
os.environ.clear()
os.environ.update(HOME=str(fixture.parent),PATH='/usr/bin:/bin',GIT_CONFIG_NOSYSTEM='1')
def command(*args):
    result=sp.run(args,capture_output=True,text=True)
    event(args,result.returncode,result.stdout,result.stderr)
    result.check_returncode()
    return result.stdout
command('git','init','-qb','main')
src=Path('sibling.py')
src.write_text("answer = 0\n")
command('git','add','.')
command('git','-c','user.name=Fixture','-c','user.email=proof@example.invalid','commit','-qm','base')
command(vepo,'init')
ids={}
for name,n in [('left',42),('right',7)]:
    command(vepo,'new',name)
    command(vepo,'edit',name,'sibling.py','--replace','0','--with',str(n))
    ids[n]=json.loads(command(vepo,'read',name,'sibling.py','--json'))['delta_id']
assert len(set(ids.values()))==2 and all(len(d)==64 for d in ids.values())
registry=Path('.vepo/pnpm-runs')
body="""
import sys; sys.path.insert(0,"/work")
import sibling,time,json
from pathlib import Path
def verify():
    assert Path.cwd()==Path('/work') and Path(sibling.__file__)==Path('/work/sibling.py')
    assert Path('sibling.py').read_text()==f'answer = {sibling.answer}\\n'
verify()
assert not Path('private').exists() and not Path('.release').exists()
[mount]=[line for line in Path('/proc/self/mountinfo').read_text().splitlines() if line.split()[4]=='/work']
kind,label=mount.split(' - ')[1].split()[:2]
assert kind=='fuse' and label.startswith('vepo-')
Path('private').write_text(str(sibling.answer))
data=json.dumps(dict(answer=sibling.answer,label=label))
Path('.ready').write_text(data)
deadline=time.monotonic()+35
while not Path('.release').exists():
    assert time.monotonic()<deadline
    time.sleep(.02)
verify()
assert Path('private').read_text()==str(sibling.answer)
print(data)
"""
argv=['/usr/bin/python3','-IB','-c',body]
def rpc(tool,arguments):
    return dict(jsonrpc='2.0',id=42,method='tools/call',params=dict(name=tool,arguments=arguments))
def send(p,msg):
    event('send',p.pid,msg)
    p.stdin.write(json.dumps(msg)+'\n')
    p.stdin.flush()
def start(*args):
    p=sp.Popen([vepo,*args],stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE,text=True)
    event('spawn',p.pid,args)
    return p
def pins():
    with sqlite3.connect("file:.vepo/vepo.db?mode=ro",uri=True) as db:
        rows=list(db.execute('SELECT delta_id,owner_pid FROM pinned_gc_roots'))
    event('pins',rows)
    return rows
def ready(procs,answers):
    deadline=time.monotonic()+12
    while time.monotonic()<deadline:
        rs=list(registry.glob('*/root/.ready'))
        if len(rs)==len(answers) and all(r.stat().st_size>0 for r in rs):
            observed={}
            for marker in rs:
                info=json.loads(marker.read_text())
                root=marker.parent
                n=info['answer']
                event('ready',root,info,(root/'sibling.py').read_text(),(root/'private').read_text())
                assert (root/'sibling.py').read_text()==f'answer = {n}\n' and (root/'private').read_text()==str(n)
                observed[n]=(root,info['label'])
            assert sorted(observed)==sorted(answers)
            assert len({label for root,label in observed.values()})==len(answers)
            assert all(p.poll() is None for p in procs)
            rows=pins()
            assert all((ids[n],p.pid) in rows for n,p in zip(answers,procs))
            return observed
        for p in procs:
            if p.poll() is not None:
                event('early',p.pid,p.returncode,p.communicate())
                raise RuntimeError('early exit')
        time.sleep(.03)
    raise RuntimeError('not ready')
def retired():
    mounts=[m for m in Path('/proc/self/mountinfo').read_text().splitlines() if str(fixture) in m]
    event('mounts',mounts,'attempts',list(registry.iterdir()))
    assert not mounts and not list(registry.iterdir()) and not pins()
    assert src.read_text()=='answer = 0\n' and not any(Path(n).exists() for n in ['private','.ready','.release'])
def overlap():
    a=start('run',ids[42],'--virtual','--no-capture','--',*argv)
    b=start('mcp')
    send(b,rpc('vepo_run',dict(delta=ids[7],virtual=True,capture=False,command=argv)))
    seen=ready([a,b],[42,7])
    for root,label in seen.values():
        event('release',root)
        (root/'.release').touch()
    left,err=a.communicate(timeout=12)
    event('cli',a.returncode,left,err)
    right,err2=b.communicate(timeout=12)
    event('mcp',b.returncode,right,err2)
    assert a.returncode==b.returncode==0
    assert json.loads(left)==dict(answer=42,label=seen[42][1]) and 'delta='+ids[42] in err and 'retired=true' in err
    result=json.loads(json.loads(right)['result']['content'][0]['text'])
    assert result['delta_id']==ids[7] and result['receipt']['retired'] and result['exec']['exit_code']==0
    assert json.loads(result['exec']['stdout'])==dict(answer=7,label=seen[7][1])
    retired()
    for n in [42,7]:
        assert command(vepo,'run',ids[n],'--virtual','--no-capture','--','/usr/bin/python3','-IB','-c',"import sys; sys.path.insert(0,'/work'); import sibling, pathlib; assert not pathlib.Path('private').exists(); print(sibling.answer)").strip()==str(n)
    retired()
    event('overlap PASS')
if sys.argv[2]=='overlap':
    overlap()
def disconnect(mode):
    snapshot=dict(generation=1,checks=[dict(key="unit",inputs=[ids[42]],argv=argv)])
    is_cli=mode.startswith('cli')
    p=start('live' if is_cli else 'mcp')
    send(p,snapshot if is_cli else rpc('vepo_live',dict(snapshot=snapshot)))
    if mode=='mcp-eof': p.stdin.close()
    seen=ready([p],[42])
    children=[]
    def discover(pid):
        for f in Path(f'/proc/{pid}/task').glob('*/children'):
            for child in f.read_text().split():
                child=int(child)
                children.append((child,Path(f'/proc/{child}/comm').read_text().strip()))
                discover(child)
    discover(p.pid)
    event('children',children)
    assert any('python' in name for pid,name in children)
    event('trigger',mode)
    if mode=='cli-cancel':
        p.send_signal(signal.SIGINT)
    elif mode=='mcp-cancel':
        send(p,dict(jsonrpc='2.0',method='notifications/cancelled',params=dict(requestId=42)))
        import select
        assert select.select([p.stdout],[],[],10)[0]
        reply=json.loads(p.stdout.readline())
        event('reply',reply)
        assert reply['result']['isError']
        retired()
        p.stdin.close()
    else:
        p.stdout.close()
    rc=p.wait(timeout=12)
    event('completed',rc,p.stderr.read(),p.stdout.read() if not p.stdout.closed else 'closed')
    assert (rc==0)==(mode=='mcp-cancel')
    retired()
    remaining=[pid for pid,name in children if Path(f'/proc/{pid}').exists()]
    event('remaining children',remaining)
    assert not remaining
    event(mode,'PASS')
if sys.argv[2]!='overlap':
    disconnect(sys.argv[2])
