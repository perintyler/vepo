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
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'names86'))
from online import Online
from pathlib import Path
import contextlib,subprocess,sys,json,os,hashlib
root,exe,lib,output=map(lambda x:Path(x).resolve(),sys.argv[1:])
root.mkdir(mode=0o700)
env={k:v for k,v in os.environ.items() if not k.startswith(('VEPO_','GIT_'))}
env.update(HOME=str(root),GIT_CONFIG_NOSYSTEM='1')
calls=requests=occurrences=0
recipe=('b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6','syntax.go.v1')
print('tools',recipe,flush=True)
assert hashlib.sha256(exe.read_bytes()).hexdigest()==recipe[0]
assert hashlib.sha256(lib.read_bytes()).hexdigest()=='2188e1f07b7823cd7bffa16c3392cc2d87894f8cfe190f28c19871c95e7a47ec'
digest=hasher(lib)
def args(*a):
    global calls
    assert calls<160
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
            assert occurrences<=280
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
from collections import Counter
import random
gen=random.Random(107)
def noisy(n):return bytes(gen.choices(range(33,127),k=n))
sources=[b'package p\n//'+c+b'\n'+end for c,end in [
    (b'a'*262144,b'var x int\n'),(b'b'*262144,b'func f(\n'),
    (noisy(262144),b'var z int\n'),(b'x',b'var a int\n')]]
sources += [b'package p\n//'+noisy(256)+b'\nvar t int\n' for _ in range(12)]
assert sum(map(len,sources))<=4*1024**2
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

def physical(i):
    d=witnesses[pins[i],'case.go'].digest
    return root/'.vepo'/'objects'/d[:2]/d[2:]
original=[physical(i).read_bytes() for i in range(len(pins))]
for i,row in enumerate(original):print('stored',i,len(sources[i]),len(row),row[:4].hex())
@contextlib.contextmanager
def replace_file(path,data=None):
    hold=root/'hold'
    assert not hold.exists()
    path.rename(hold)
    try:
        if data is not None:
            with path.open('xb') as f:f.write(data)
        yield
    finally:
        hold.replace(path)
class Cache:
    def __init__(self,stream):
        self.ask=stream
        self.memo={}
        self.cost=Counter()
    def get(self,i,path,key):
        pin=pins[i]
        raw=None
        prior=None
        if path=='case.go' and key==recipe:
            self.cost['opens']+=1
            try:
                raw=physical(i).read_bytes()
                self.cost['encoded']+=len(raw)
            except OSError:self.cost['errors']+=1
            prior=self.memo.get((pin,path,key))
        weak=None
        if prior is not None and raw is not None and len(prior[0])==len(raw):
            weak=prior[1]
            self.cost['compare_cap']+=len(raw)
            if raw==prior[0]:
                self.cost.update(hits=1,hit_stored=len(raw),hit_source=len(sources[i]))
                return prior[1],weak,True,None
        self.cost['native']+=1
        row=self.ask([pin],[path])
        self.cost['parses']+=row['parses']
        outcome=row['report']['results'][0]
        if raw is not None and outcome['status'] in ('clean','parse_error'):
            f,=outcome['files']
            w=witnesses[pin,path]
            assert f['digest']==w.digest and f['executable']==w.executable
            self.memo[pin,path,key]=(raw,row['report'])
            self.cost['publish']+=1
        return row['report'],weak,False,row
trace=[]
with stream() as warm,stream() as back:
    cache=Cache(back)
    def step(i,tag,path='case.go',key=recipe):
        got,weak,hit,used=cache.get(i,path,key)
        hot=warm([pins[i]],[path])
        with stream() as ask:cold=ask([pins[i]],[path])
        assert hot['report']==cold['report']
        ok=got==hot['report']
        diff=weak is not None and weak!=hot['report']
        event=dict(i=i,tag=tag,got=got,weak_diff=diff,hit=hit,used=used,hot=hot,cold=cold,ok=ok,cost=dict(cache.cost))
        trace.append(event)
        print(len(trace),tag,i,hit,hot['report']['results'][0]['status'],ok,diff,flush=True)
        if tag!='outside-base':assert ok
    for i in range(16):step(i,'distinct')
    for i in range(4):
        for _ in range(5):step(i,'repeat')
    for i in (0,1,3):
        with replace_file(physical(i)):step(i,'missing')
        step(i,'restore')
        with replace_file(physical(i),b'x'*len(original[i])):step(i,'same-size')
        step(i,'restore')
    with replace_file(physical(0),b'VRAW'+sources[0]):
        step(0,'reencoded')
        step(0,'reencoded')
    step(0,'restore-encoding')
    step(0,'changed-key',key=(recipe[0],'other'))
    step(0,'absent-path',path='missing.go')
    with replace_file(root/'.git'/'objects'/base[:2]/base[2:]):
        step(0,'outside-base')
    step(0,'restored-base')
    print('work',cache.cost,'saved envelopes',sum(len(v[0]) for v in cache.memo.values()))
    assert any(e['weak_diff'] and e['tag']=='same-size' for e in trace)
    assert all(e['hot']['report']['results'][0]['status']=='unavailable' for e in trace if e['tag'] in ('missing','same-size'))
    assert all(e['hot']['report']['results'][0]['status']=='clean' for e in trace if e['tag']=='reencoded')
for i,pin in enumerate(pins):
    assert physical(i).read_bytes()==original[i]
    assert json.loads(read(pin,'case.go').stdout)['content'].encode()==sources[i]
print('calls',calls,'syntax',requests,occurrences)
print('native parses',*[sum(e[k]['parses'] for e in trace) for k in ('hot','cold')])
output.write_text(json.dumps(trace,sort_keys=True,indent=1)+'\n')
