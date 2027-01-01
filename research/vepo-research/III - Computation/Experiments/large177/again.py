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
    assert calls<1100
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
            assert occurrences<=150000
            wire=json.dumps(dict(paths=paths,deltas=ids),separators=(',',':'))+'\n'
            process.stdin.write(wire)
            process.stdin.flush()
            response=process.stdout.readline()
            row=json.loads(response)
            row.update(request_frame=wire,response_frame=response)
            row['wire']=len(wire.encode())+len(response.encode())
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
import zlib
from collections import Counter
from gather import gather,matching
# Reproduce fixture.restore's loose test objects with different inert messages
def test_base(i):
    obj=zlib.decompress((root/'.git'/'objects'/base[:2]/base[2:]).read_bytes())
    data=obj.split(b'\0',1)[1]+f'row {i}\n'.encode()
    body=b'commit '+str(len(data)).encode()+b'\0'+data
    oid=hashlib.sha1(body).hexdigest()
    p=root/'.git'/'objects'/oid[:2]/oid[2:]
    p.parent.mkdir(exist_ok=True)
    with p.open('xb') as f:f.write(zlib.compress(body))
    return oid,p
paths=['left.go','right.go']
sources={1:b'package p\nvar x int\n',2:b'package p\nfunc f(\n',4:b'package p\nvar y = )\n',8:b'package p\nvar z int\n'}
sources={k<<(4*g):f'// group {g:02d}\n'.encode()+v for k,v in sources.items() for g in range(16)}
ids={k:digest(v) for k,v in sources.items()}
rows=[5,5,6,9,10,10]
rows=[m<<(4*g) for g in range(16) for m in rows]
pins=[]
bases=[]
objects={}
def col(i,j):return rows[i]&((3 if j==0 else 12)<<(4*(i//6)))
def verify(i):
    for j,path in enumerate(paths):
        assert json.loads(read(pins[i],path).stdout)==dict(delta_id=pins[i],path=path,content=sources[col(i,j)].decode(),executable=False)
for i in range(96):
    b,p=test_base(i)
    bases.append(b)
    objects[b]=p
    ref=f'fork{i}'
    call('new',ref,'--base',b)
    pin=latest(ref)['new_delta_id']
    for j,path in enumerate(paths):
        call('edit',ref,path,'--expected-delta-id',pin,'--expected-digest','<missing>','--stdin',data=sources[col(i,j)].decode())
        rec=latest(ref)
        assert rec['old_delta_id']==pin
        pin=rec['new_delta_id']
    pins.append(pin)
    verify(i)
    print(i,b,pin,flush=True)
assert len(set(pins))==len(set(bases))==96
for d in ids.values():objects[d]=root/'.vepo'/'objects'/d[:2]/d[2:]
trusted={k:p.read_bytes() for k,p in objects.items()}
print('pin',pin,'objects',[(k,len(v)) for k,v in trusted.items()],flush=True)
held={}
def adjust(absent,cost):
    for k,p in objects.items():
        if k in absent and k not in held:
            target=root/('hold-'+k)
            assert not target.exists()
            p.rename(target)
            held[k]=target
            cost['withdraw']+=1
        if k not in absent and k in held:
            hold=held[k]
            assert not p.exists()
            hold.rename(p)
            del held[k]
            cost['restore']+=1

inc=[{p:col(i,j) for j,p in enumerate(paths)} for i in range(96)]
orders=[[p] for p in paths]+[paths,paths[::-1]]
# Stable permutation from sorting labels with SHA256, align all-dead at phase 0.
def perm(g):
    return [0]+sorted(range(1,64),key=lambda i:hashlib.sha256(f'large177/{g}/{i}'.encode()).digest())
cols=[perm(g) for g in range(16)]
def panel(t):return sum(cols[g][t]<<(6*g) for g in range(16))
cases=[(panel(t),0) for t in range(64)]
full=(1<<96)-1
cases+=[(a,f) for a in (full,panel(13),0) for f in (1,(1<<64)-1,int('a5'*8,16),0)]
assert len(cases)<=82
print('setup',calls,'cases',len(cases),flush=True)
cost=Counter()
trace=[]
modes=['xyb','xy','both','native']
stats={m:Counter() for m in modes}
try:
    with contextlib.ExitStack() as st:
        clients={m:st.enter_context(stream()) for m in modes}
        hot=st.enter_context(stream())
        for t,(a,loss) in enumerate(cases):
            removed={b for i,b in enumerate(bases) if not a>>i&1}|{v for c,v in ids.items() if loss&c}
            adjust(removed,cost)
            result={m:gather(pins,bases,inc,ids,orders,clients[m],m) for m in modes}
            observed=[hot(pins,o) for o in orders]
            idx=t%4
            with stream() as ask:fresh=ask(pins,orders[idx])
            assert fresh['report']==observed[idx]['report']
            active=[i for i in range(96) if a>>i&1]
            live=[rows[i] for i in active]
            need={c for g in live for c in ids if c&g}
            oracle=96+len(need)-len(matching(live))
            for m,z in result.items():
                assert z['reports']==[e['report'] for e in observed] and z['active']==active,(t,m)
                assert z['probes']>=oracle
                stats[m].update(z['log'])
                if t<64:assert z['log'].get('recovered',0)==0
                for k in ['probes','calls','parses','wire']:stats[m][k]+=z[k]
                stats[m]['extra']+=z['probes']-oracle
            cost.update(cold=fresh['parses'],warm=sum(e['parses'] for e in observed),oracle=oracle)
            trace.append(dict(active=a,missing=loss,result=result,observed=observed,fresh=fresh,oracle=oracle))
    adjust(set(),cost)
finally:adjust(set(),cost)
for i in range(96):verify(i)
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
print(stats,cost,calls,requests,occurrences)
import gzip
with gzip.open(output,'wt',compresslevel=1) as f:f.write(json.dumps(trace,separators=(',',':'),sort_keys=True)+'\n')
assert calls<=1100

