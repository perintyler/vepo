import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'reader62'))
from reader import Witness,combine,server
import sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bind61'))
from adapter import hasher
from compiler import compile_table,evidence,cost,work,positions,model
from branch import Branch,derive,asdict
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
table=compile_table()
print('compile',table,dict(cost),dict(work),flush=True)
def source(j):
    raw=bytearray(model)
    for k,pos in enumerate(positions):
        bit=(k%6<3)
        for t,z in enumerate([3,9,0,1,6]):
            if k==z and j>>t&1:bit=not bit
        raw[pos]=10 if bit else 32
    return bytes(raw)
sources=[source(j) for j in range(32)]+[b'package p\nvar a int\n']
assert len(set(sources))==33
pins=[]
witnesses={}
ledger=[]
edges={}
verified={}
for j,src in enumerate(sources):
    ref=f'fork{j}'
    prior=0<j<32
    origin=pins[j&(j-1)] if prior else parent
    old=verified[origin] if prior else None
    previous=digest(old) if prior else '<missing>'
    call('fork',origin,ref)
    call('edit',ref,'case.go','--expected-delta-id',origin,'--expected-digest',previous,'--stdin',data=src.decode())
    item=latest(ref)
    assert item['old_delta_id']==origin
    pin=item['new_delta_id']
    row=json.loads(read(pin,'case.go').stdout)
    assert row==dict(delta_id=pin,path='case.go',content=src.decode(),executable=False)
    data=row['content'].encode()
    verified[pin]=data
    witnesses[pin,'case.go']=Witness(pin,'case.go',row['executable'],digest(data))
    if j<32:edges[pin]=derive(pin,origin,edges.get(origin),old,data,digest)
    pins.append(pin)
assert len(set(pins))==len(pins)
assert {e.sign for e in edges.values()}=={0,1,-1}
assert (edges[pins[1]].state,edges[pins[2]].state)==(11,10)
print('setup',base,parent,calls,len(model),flush=True)
output.with_suffix('.setup').write_text(json.dumps(dict(table=table,compiler=evidence,edges=[asdict(e) for e in edges.values()],pins=pins),indent=1)+'\n')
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
    engine=Branch(read,digest,witnesses,edges,table,exe,probe,recipe)
    A,B=pins[1:3]
    ids=[A,*[pins[j^(j>>1)] for j in range(32)],B]
    first=trial('tree',engine,ids)
    assert len({r['files'][0]['issue']['byte_column'] for r in first})==2
    assert not engine.cost['fallback']
    assert trial('repeat',engine,list(reversed(ids)))==list(reversed(first))
    arow,brow=trial('siblings',engine,[A,B])
    blob=digest(sources[1])
    path=root/'.vepo'/'objects'/blob[:2]/blob[2:]
    hold=root/'unavailable'
    path.rename(hold)
    try:
        lost,=trial('loss',engine,[A])
        assert lost['status']=='unavailable'
    finally:hold.rename(path)
    assert trial('restore',engine,[A])==[arow]
    a,b=edges[A],edges[B]
    for tag,bad in [('state',replace(a,state=b.state)),('edge',replace(a,state=b.state,index=b.index)),('parent',replace(a,parent=B))]:
        engine.cache[A]=bad
        assert trial(tag,engine,[A,B])==[arow,brow]
        assert records[tag]['adapter']['events'][0]['reject']=='state'
        engine.cache[A]=a
    trial('recipe',engine,[A],key=('changed',recipe[1]))
    trial('scope',engine,[pins[-1]])
    trial('missing_path',engine,[B],path='absent.go')
    assert trial('intact',engine,[A,B])==[arow,brow]
output.with_suffix('.ledger').write_text(json.dumps(ledger,sort_keys=True,indent=1)+'\n')
# Recount from the same fresh successful replies, independently of propagation.
counts=0
it=iter(ledger[1:])
for batch in records.values():
    for ev,result in zip(batch['adapter']['events'],batch['adapter']['report']['results'],strict=True):
        if ev.get('reject')=='scope':continue
        rec=next(it)
        assert rec['request']['params']['arguments']['delta']==ev['pin']
        if ev.get('reject')=='read':continue
        buf=rec['response']['result']['structuredContent']['content'].encode()
        assert all((v in (10,32) if k==64 else k==v) for k,v in zip(model,buf,strict=True))
        val=sum((2 if k<6 else 1)*(buf[p]==10) for k,p in enumerate(positions))
        assert val==edges[ev['pin']].state
        f=result['files'][0]
        issue=f['issue']
        assert f['digest']==digest(buf) and table[val]==f"{issue['line']}:{issue['byte_column']}:{issue['message']}"
        counts+=1
assert not list(it)
print('recounts',counts,'positions',counts*12)
print('witnesses',len(witnesses),'fixture bytes',sum(map(len,sources)),'mcp reads',len(ledger)-1,'tx rx',sum(a['tx'] for a in ledger),sum(a['rx'] for a in ledger))
print('processes',calls,'syntax requests',requests,'occurrences',occurrences)

