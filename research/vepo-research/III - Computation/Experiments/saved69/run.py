import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'reader62'))
from reader import Witness,combine,server
import sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bind61'))
from adapter import hasher
from online import Online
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
    assert calls<200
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
            assert occurrences<=400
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
pattern=b'package\nc f(){t: ,/*@@@@\n*/]:}'
complex_model=b'package p\n* y func . for /*'+b'@'*80+b'\n*/ ] int\n\nfunc g() {}\n'
weights=[15,0,80,1,3,6,8,9,11,12,13,14,16,17,18,49]
policy=b'package p\n//@@\nvar x = )\n'
def make(model,j):
    bits=iter(range(model.count(b'@')))
    return bytes((10 if j>>next(bits)&1 else 32) if b==64 else b for b in model)
sources=[make(pattern,j) for j in range(16)]+[b'package p\nvar a int\n',make(policy,1)]+[make(complex_model,(1<<k)-1) for k in weights]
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
def family(model):
    return Online(read,digest,pins,model,exe,probe,recipe)

records={}
def trial(tag,who,ids,path='case.go',key=recipe):
    before=calls
    actual=who.run(ids,path,fallback,key)
    adapter_calls=calls-before
    expected=oracle(ids,[path])
    with stream() as fresh:cold=fresh(ids,[path])
    records[tag]=dict(adapter=actual,warm=expected,cold=cold,reads_launched=adapter_calls)
    output.write_text(json.dumps(records,sort_keys=True,indent=1)+'\n')
    assert expected['report']==cold['report']==actual['report'],(tag,[(a,b) for a,b in zip(actual['report']['results'],expected['report']['results']) if a!=b][:1])
    print(tag,'n',len(ids),'cold',cold['parses'],'warm',expected['parses'],'new processes',adapter_calls,'accumulated',actual['cost'],flush=True)
    return actual['report']['results']
with server(args('mcp'),root,env,witnesses,digest,ledger) as read,stream() as oracle,stream() as fallback:
    engine=family(pattern)
    ids=[pins[5],*pins[:16],pins[5]]
    first=trial('matrix',engine,ids)
    assert engine.cost['probes']==2 and not engine.cost['fallback']
    assert len({r['files'][0]['issue']['byte_column'] for r in first})==2
    assert trial('repeat',engine,ids)==first
    complex_client=family(complex_model)
    keys=[pins[18],*pins[18:],pins[19]]
    other=trial('complex',complex_client,keys)
    assert len({r['files'][0]['issue']['byte_column'] for r in other})==2
    assert not complex_client.cost['fallback']
    n=complex_client.cost['probes']
    assert trial('complex_repeat',complex_client,list(reversed(keys)))==list(reversed(other))
    assert n==complex_client.cost['probes'] and engine.cost['probes']==2
    print('learning',n,complex_client.cover,flush=True)
    sample=[pins[0],pins[3],pins[0]]
    blob=digest(sources[3])
    path=root/'.vepo'/'objects'/blob[:2]/blob[2:]
    assert path.is_file(),(blob,list((root/'.vepo'/'objects').glob('*/*'))[:2])
    hold=root/'unavailable'
    path.rename(hold)
    try:
        lost=trial('loss',engine,sample)
        assert [x['status'] for x in lost]==['parse_error','unavailable','parse_error']
    finally:hold.rename(path)
    restored=trial('restored',engine,sample)
    assert restored==[first[1],first[4],first[1]]
    trial('off_template',engine,[pins[16],pins[3],pins[16]])
    trial('changed_recipe',engine,[pins[5],pins[4]],key=('changed',recipe[1]))
    trial('missing_path',engine,sample,path='absent.go')
    trial('guard',family(policy),[pins[17]])
output.with_suffix('.ledger').write_text(json.dumps(ledger,sort_keys=True,indent=1)+'\n')
w=witnesses[pins[5],'case.go']
r=ledger[1]['response']['result']['structuredContent']
for bad in [replace(w,executable=True),replace(w,delta=pins[1]),replace(w,digest='0'*64)]:
    try:combine((pins[5],'case.go'),bad,r,digest,w)
    except ValueError:pass
    else:raise AssertionError
assert combine((pins[5],'case.go'),replace(w,executable=True),r,digest,replace(w,executable=True))['executable']
print('witnesses',len(witnesses),'fixture bytes',sum(map(len,sources)),'mcp reads',len(ledger)-1,'tx rx',sum(a['tx'] for a in ledger),sum(a['rx'] for a in ledger))
print('processes',calls,'syntax requests',requests,'occurrences',occurrences)

