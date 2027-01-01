import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'reader62'))
from reader import Witness,combine,server
import sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bind61'))
from adapter import hasher

from fixture import restore
from pathlib import Path
import contextlib,subprocess,sys,json,os,hashlib
root,exe,probe,lib,output=map(lambda x:Path(x).resolve(),sys.argv[1:])
root.mkdir(mode=0o700)
env={k:v for k,v in os.environ.items() if not k.startswith(('VEPO_','GIT_'))}
env.update(HOME=str(root),GIT_CONFIG_NOSYSTEM='1')
calls=requests=occurrences=0
recipe=('b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6',hashlib.sha256(probe.read_bytes()).hexdigest())
print('tools',recipe,flush=True)
assert hashlib.sha256(exe.read_bytes()).hexdigest()==recipe[0]
assert hashlib.sha256(lib.read_bytes()).hexdigest()=='2188e1f07b7823cd7bffa16c3392cc2d87894f8cfe190f28c19871c95e7a47ec'
digest=hasher(lib)
def args(*a):
    global calls
    assert calls<80
    calls+=1
    return [exe,'-C',root,*a]
def call(*a,data=None,check=True):
    r=subprocess.run(args(*a),input=data,text=True,capture_output=True,timeout=20,cwd=root,env=env)
    if check and r.returncode:raise RuntimeError((a,r.returncode,r.stderr))
    return r
def read(pin,path):
    return call('read',pin,path,'--json',check=False)
def latest(ref):
    return json.loads(call('op','log','--ref',ref,'-l','1','--json').stdout)[0]
@contextlib.contextmanager
def stream():
    with subprocess.Popen(args('syntax','--stream'),cwd=root,env=env,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as process:
        def ask(ids,paths):
            global requests,occurrences
            requests+=1
            occurrences+=len(paths)*len(ids)
            assert occurrences<=100
            process.stdin.write(json.dumps(dict(paths=paths,deltas=ids))+'\n')
            process.stdin.flush()
            row=json.loads(process.stdout.readline())
            assert [r['delta_id'] for r in row['report']['results']]==ids,row
            return row
        try:yield ask
        finally:
            process.stdin.close()
            assert process.wait(timeout=10)==0
subprocess.run(['git','init','-q','-b','main'],env=env,cwd=root,check=True)
base=restore(root)
assert base=='9b3d5493b7862cc53c4bd4f6e7ea62e73d35703f'
call('init')
call('new','left','--base',base)
parent=latest('left')['new_delta_id']
assert json.loads(read(parent,'a.rs').stdout)['content']=='fn broken(\n'
sources=[b'package p\nvar qq int\n',b'package p\nvar qx int\n']
pins=[]
witnesses={}
ledger=[]
for j,src in enumerate(sources):
    ref=f'fork{j}'
    call('fork',parent,ref)
    call('edit',ref,'case.go','--expected-delta-id',parent,'--expected-digest','<missing>','--stdin',data=src.decode())
    item=latest(ref)
    assert item['old_delta_id']==parent
    pin=item['new_delta_id']
    row=json.loads(read(pin,'case.go').stdout)
    witnesses[pin,'case.go']=Witness(pin,'case.go',row['executable'],digest(row['content'].encode()))
    assert row==dict(delta_id=pin,path='case.go',content=src.decode(),executable=False)
    pins.append(pin)
assert len(set(pins))==len(pins)
print('setup',base,parent,calls,flush=True)
A,B=pins
blob=digest(sources[0])
path=root/'.vepo'/'objects'/blob[:2]/blob[2:]
hold=root/'unavailable'
extra=[]
events=[]
def observe(label,reader,warm):
    mr=reader(A,'case.go')
    ordinary=read(A,'case.go')
    hot=warm([A],['case.go'])
    with stream() as fresh:cold=fresh([A],['case.go'])
    assert hot['report']==cold['report']
    if mr.returncode==0:assert json.loads(mr.stdout)['content'].encode()==sources[0]
    result=cold['report']['results'][0]
    event=dict(label=label,exists=path.is_file(),mcp=mr.returncode,cli=ordinary.returncode,status=result['status'],warm=hot,cold=cold,error=ordinary.stderr)
    events.append(event)
    print(label,event['exists'],event['mcp'],event['cli'],event['status'],hot['parses'],cold['parses'],flush=True)
    assert bool(ordinary.returncode)!=event['exists']
    assert event['status']==('clean' if event['exists'] else 'unavailable')
with server(args('mcp'),root,env,witnesses,digest,ledger) as current, stream() as warm:
    assert path.is_file() and not hold.exists()
    observe('initial',current,warm)
    path.rename(hold)
    try:
        observe('immediate',current,warm)
        observe('again',current,warm)
        with server(args('mcp'),root,env,witnesses,digest,extra) as cold_reader:
            observe('fresh_server',cold_reader,warm)
        assert current(B,'case.go').returncode==0
        observe('neighbor',current,warm)
    finally:hold.rename(path)
    observe('restored',current,warm)
    observe('repeat',current,warm)
output.write_text(json.dumps(dict(log=ledger,extra=extra,events=events),indent=1,sort_keys=True)+'\n')
print('final',calls,requests,occurrences,len(ledger)-1,len(extra)-1)
