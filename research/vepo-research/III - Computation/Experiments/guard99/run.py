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
    assert calls<150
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
            assert occurrences<=260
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
sources=[b'package p\nvar q'+bytes([65+i])*(1+i)+b' int\n' for i in range(16)]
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
class Guard(Online):
    def __init__(self,method,mcp):
        self.possible=set()
        self.mcp=mcp
        self.method=method
        super().__init__(self.fetch,digest,pins,exe,probe,recipe)
    def fetch(self,pin,path):
        if pin in self.possible:
            assert self.method=='cli'
            self.cost['fresh_read']+=1
            row=read(pin,path)
            if not row.returncode:
                r=json.loads(row.stdout)
                assert Witness(pin,path,r['executable'],digest(r['content'].encode()))==witnesses[pin,path]
            return row
        self.cost['mcp']+=1
        out=self.mcp(pin,path)
        if out.returncode:self.possible.add(pin)
        else:self.possible={pin}
        return out
    def project_one(self,pin,path,key,native):
        before=sorted(self.possible)
        if key!=recipe or path!='case.go' or pin not in self.registered:
            route='outside'
        elif pin not in self.possible:route='mcp'
        else:route=self.method
        if route=='native':
            self.cost['bypass']+=1
            self.cost['fallback']+=1
            row=native([pin],[path])
            self.cost['fallback_parses']+=row['parses']
            result=dict(report=row['report'],events=[dict(pin=pin,native=row,reject='possible')],cost=dict(self.cost))
        else:result=super().run([pin],path,native,key)
        result.update(route=route,before=before,after=sorted(self.possible))
        return result
logs=[[],[],[]]
trace=[]
with contextlib.ExitStack() as st:
    readers=[st.enter_context(server(args('mcp'),root,env,witnesses,digest,x)) for x in logs]
    natives=[st.enter_context(stream()) for _ in readers]
    unguarded=Online(readers[2],digest,pins,exe,probe,recipe)
    guarded=[Guard(method,r) for method,r in zip(['cli','native'],readers)]
    warm=st.enter_context(stream())
    def step(tag,i,path='case.go',key=recipe):
        pin=pins[i]
        cli,alt=[g.project_one(pin,path,key,v) for g,v in zip(guarded,natives)]
        old=unguarded.run([pin],path,natives[2],key)
        hot=warm([pin],[path])
        with stream() as ask:cold=ask([pin],[path])
        ok=old['report']==hot['report']
        event=dict(tag=tag,index=i,pin=pin,cli=cli,alt=alt,old=old,warm=hot,cold=cold,match=ok)
        trace.append(event)
        print(tag,i,cli['route'],alt['route'],cold['report']['results'][0]['status'],ok,flush=True)
        assert hot['report']==cold['report']==cli['report']==alt['report']
    @contextlib.contextmanager
    def fault(i):
        blob=digest(sources[i])
        obj=root/'.vepo'/'objects'/blob[:2]/blob[2:]
        hold=root/'hold'
        assert obj.is_file() and not hold.exists()
        obj.rename(hold)
        try:yield
        finally:hold.rename(obj)
    step('prime',0)
    with fault(0):
        step('adjacent',0)
        step('again',0)
        step('moved',1)
        step('after_B',0)
        step('failed_again',0)
        step('possible_B',1)
    step('repaired',0)
    step('B',1)
    with fault(1):
        step('wrong_recipe',2,key=('other',recipe[1]))
        step('missing_path',2,path='absent.go')
        step('adjacent_B',1)
    step('repair_B',1)
    step('stable_B',1)
    for i in range(2,16):step('singleton',i)
    assert all(x.cost['probes']==1 for x in guarded)
    print('policies',*[dict(x.cost) for x in guarded],flush=True)
output.write_text(json.dumps(dict(trace=trace,logs=logs),sort_keys=True,indent=1)+'\n')
print('calls',calls,requests,occurrences,'mcp counts',[len(q)-1 for q in logs])
print('parses',*[sum(x[key]['parses'] for x in trace) for key in ['warm','cold']])
print('disagreements',[x['tag'] for x in trace if not x['match']])
