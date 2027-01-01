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
            assert occurrences<=300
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

src=(Path(__file__).parent.parent/'colors100/test.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='2ed8eaee5241754d4c03cbf57fd26c39923d28fc7349aaeb0a25fe64f13a1e7b'
planner={}
exec(src.decode().split('\nfor k in range(4):')[0],planner)
plan,dual,Counter=(planner[key] for key in ('plan','dual','Counter'))
word=[v for a in range(0,12,3) for v in (a,a,a+1,a+2,a,a)]
word.extend([12,12,12,12,13,13,13,14,14,14,14,15,15,15,15,15,15])
word+=word[24:]+[v for a in (0,3) for v in (a,a,a+1,a+2,a+1,a+1)]
class Pool:
    def __init__(self,k,mode,stack):
        self.mode=mode
        self.states=[-1]*k
        self.used=[-1]*k
        self.logs=[]
        self.native=stack.enter_context(stream())
        self.slots=[stack.enter_context(contextlib.ExitStack()) for _ in range(k)]
        self.readers=[self.open(j) for j in range(k)]
        self.online=Online(self.fetch,digest,pins,exe,probe,recipe)
        self.cost=self.online.cost
        self.pending=None
        self.paid=Counter()
        self.healthy=()
    def open(self,j):
        log=[]
        self.logs.append(log)
        return self.slots[j].enter_context(server(args('mcp'),root,env,witnesses,digest,log))
    def fetch(self,pin,path):
        assert not self.did_fetch
        self.did_fetch=True
        row=self.readers[self.slot](pin,path)
        self.error=bool(row.returncode)
        return row
    def serve(self,t,x):
        k=len(self.states)
        before=list(self.states)
        if self.mode=='plan':
            if self.pending is None:
                self.cost.update(plans=1,positions=len(word)-t)
                self.pending=iter(plan(word[t:],tuple(self.states))[0])
            j=next(self.pending)
        elif self.mode=='lru':
            j=min((r for r,v in enumerate(self.states) if v!=x),key=self.used.__getitem__,default=None)
        else:
            j=next((r for r,v in enumerate(self.states) if v!=x),None)
        if j is None:
            assert all(v==x for v in self.states)
            row=self.native([pins[x]],['case.go'])
            self.cost.update(bypass=1,fallback=1,fallback_parses=row['parses'])
            data=dict(report=row['report'],events=[dict(native=row)])
            if row['report']['results'][0]['status']=='clean':self.paid[x]+=1
            else:self.cost['failed_bypass']+=1
        else:
            assert self.states[j]!=x
            self.used[j]=t
            self.slot=j
            self.did_fetch=False
            data=self.online.run([pins[x]],'case.go',self.native,recipe)
            assert self.did_fetch
            if self.error:
                self.slots[j].close()
                self.states[j]=-1
                self.readers[j]=self.open(j)
                self.cost['reset']+=1
                self.pending=None
            else:self.states[j]=x
        if data['report']['results'][0]['status']=='clean':
            self.healthy+=(x,)
        bound={v:dual(self.healthy,(-1,)*k,v) for v in set(self.healthy)}
        if self.mode=='plan':assert self.paid<=Counter(bound)
        return dict(slot=j,before=before,after=self.states.copy(),paid=dict(self.paid),bound=bound,
                    report=data['report'],events=data['events'],cost=dict(self.cost))
trace=[]
with contextlib.ExitStack() as st:
    pools={label:Pool(k,label,st) for k,label in [(2,'plan'),(2,'first'),(2,'lru'),(1,'single')]}
    warm=st.enter_context(stream())
    @contextlib.contextmanager
    def fault(i):
        blob=digest(sources[i])
        obj=root/'.vepo'/'objects'/blob[:2]/blob[2:]
        hold=root/'hold'
        assert obj.is_file() and not hold.exists()
        obj.rename(hold)
        try:yield
        finally:hold.rename(obj)

    for t,x in enumerate(word):
        lost=t in (25,27,28,29,34)
        with fault(x) if lost else contextlib.nullcontext():
            rows={label:p.serve(t,x) for label,p in pools.items()}
            hot=warm([pins[x]],['case.go'])
            with stream() as ask:cold=ask([pins[x]],['case.go'])
            event=dict(t=t,x=x,lost=lost,hot=hot,cold=cold,**rows)
            trace.append(event)
            assert hot['report']==cold['report']
            assert hot['report']['results'][0]['status']==('unavailable' if lost else 'clean')
            assert all(row['report']==hot['report'] for row in rows.values())
            print(t,x,lost,*[rows[label]['slot'] for label in pools],flush=True)
        if t in (23,34,40,57,63,69):
            for label,p in pools.items():print('cut',t,label,dict(p.cost),dict(p.paid),flush=True)
    for label,p in pools.items():
        assert len(p.logs)==len(p.states)+p.cost['reset']
        assert p.cost['reads']==sum(len(q)-1 for q in p.logs)
        assert p.cost['probes']==1
        print(label,'servers',len(p.logs),'MCP rpc bytes',*[sum(e[key] for q in p.logs for e in q) for key in ['tx','rx']])
for i in range(len(pins)):
    blob=digest(sources[i])
    assert (root/'.vepo'/'objects'/blob[:2]/blob[2:]).is_file()
    assert json.loads(read(pins[i],'case.go').stdout)==dict(delta_id=pins[i],path='case.go',content=sources[i].decode(),executable=False)
output.write_text(json.dumps(dict(trace=trace,logs={l:p.logs for l,p in pools.items()}),sort_keys=True,indent=1)+'\n')
assert calls==68+18+5+len(word)+16==177
print('calls requests occurrences',calls,requests,occurrences)
print('parses',*[sum(x[key]['parses'] for x in trace) for key in ['hot','cold']])
