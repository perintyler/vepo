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
from logic import apply
prefix=b'package p\n'
line=prefix+b''.join(b'var q%02d int\n'%j for j in range(76))
gap=prefix+b'var x = qq'+b' '*900+b'\n'
bad=gap[:461]+b'\t'+gap[462:]
sources=[line,gap,bad]
roots=[0,1,2]
scripts=[[],[],[]]
def child(parent,E):
    t=apply(sources[parent],E)
    assert t and t not in sources
    sources.append(t)
    roots.append(parent)
    scripts.append(E)
for i in range(16):
    w=b'q'+bytes([65+i])*(1+(i//2))
    child(0,[(10,10,b'var '+w+b' int\n'),(len(line)-12,len(line),b'')])
for i in range(12):
    k=i+1
    child(1,[(19,20,bytes([65+i])*(1+i//2)+b' '*k),(920-k,920,b'')])
child(2,[(19,20,b'Z '),(919,920,b'')])
child(0,[(10,10,b'var qZ = )\n'),(len(line)-12,len(line),b'')])
assert len(sources)==33
pins=[]
witnesses={}
ledger=[]
for j,src in enumerate(sources):
    ref=f'fork{j}'
    par=parent if j<3 else pins[roots[j]]
    want='<missing>' if j<3 else digest(sources[roots[j]])
    call('fork',par,ref)
    call('edit',ref,'case.go','--expected-delta-id',par,'--expected-digest',want,'--stdin',data=src.decode())
    item=latest(ref)
    assert item['old_delta_id']==par
    pin=item['new_delta_id']
    row=json.loads(read(pin,'case.go').stdout)
    witnesses[pin,'case.go']=Witness(pin,'case.go',row['executable'],digest(row['content'].encode()))
    assert row==dict(delta_id=pin,path='case.go',content=src.decode(),executable=False)
    pins.append(pin)
assert len(set(pins))==len(pins)
print('setup',base,parent,calls,flush=True)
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
    engine=Online(read,digest,pins,exe,probe,recipe)
    model={pin:(pins[roots[j]],scripts[j]) for j,pin in enumerate(pins)}
    engine.install(model.copy())
    first=trial('matrix',engine,pins[:31])
    assert engine.cost['probes']==3 and not engine.cost['fallback'] and engine.cost['u']>0
    assert all(t['status']=='clean' for t in first)
    assert trial('repeat',engine,pins[30::-1])==first[::-1]
    controls=trial('controls',engine,pins[31:])
    assert controls[-1]['status']=='parse_error'
    assert all(e['reject']=='unproved' for e in records['controls']['adapter']['events'])
    engine.plan[pins[3]]=model[pins[4]]
    engine.plan[pins[4]]=(pins[2],scripts[4])
    trial('wrong',engine,pins[3:5])
    assert all(e['reject']=='description' for e in records['wrong']['adapter']['events'])
    engine.plan=model.copy()
    sample=[pins[4],pins[3],pins[4]]
    blob=digest(sources[3])
    path=root/'.vepo'/'objects'/blob[:2]/blob[2:]
    assert path.is_file()
    hold=root/'unavailable'
    path.rename(hold)
    try:
        lost=trial('loss',engine,sample)
        assert [x['status'] for x in lost]==['clean','unavailable','clean']
    finally:hold.rename(path)
    assert trial('restored',engine,sample)==[first[4],first[3],first[4]]
    trial('changed_recipe',engine,[pins[5],pins[4]],key=('changed',recipe[1]))
    trial('missing_path',engine,sample,path='absent.go')
    trial('after',engine,[pins[16],pins[0],pins[31]])
output.with_suffix('.ledger').write_text(json.dumps(ledger,sort_keys=True,indent=1)+'\n')
w=witnesses[pins[0],'case.go']
r=ledger[1]['response']['result']['structuredContent']
for bad in [replace(w,executable=True),replace(w,delta=pins[1]),replace(w,digest='0'*64)]:
    try:combine((pins[0],'case.go'),bad,r,digest,w)
    except ValueError:pass
    else:raise AssertionError
assert combine((pins[0],'case.go'),replace(w,executable=True),r,digest,replace(w,executable=True))['executable']
print('witnesses',len(witnesses),'fixture bytes',sum(map(len,sources)),'mcp reads',len(ledger)-1,'tx rx',sum(a['tx'] for a in ledger),sum(a['rx'] for a in ledger))
print('processes',calls,'syntax requests',requests,'occurrences',occurrences)

