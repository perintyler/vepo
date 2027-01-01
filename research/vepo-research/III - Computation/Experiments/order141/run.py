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
            assert occurrences<=42000
            wire=json.dumps(dict(paths=paths,deltas=ids),separators=(',',':'))+'\n'
            process.stdin.write(wire)
            process.stdin.flush()
            line=process.stdout.readline()
            row=json.loads(line)
            row.update(tx=len(wire.encode()),rx=len(line.encode()))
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
from client import gather

objects={}
def loose(kind,data):
    body=kind+b' '+str(len(data)).encode()+b'\0'+data
    oid=hashlib.sha1(body).hexdigest()
    p=root/'.git'/'objects'/oid[:2]/oid[2:]
    p.parent.mkdir(exist_ok=True)
    with p.open('xb') as f:f.write(zlib.compress(body))
    objects[oid]=p
    return oid
paths=[f'unit{i}.go' for i in range(8)]
group=[set(paths) for _ in range(8)]
sources={1<<i:f'package p\nvar v{i} int\n'.encode() for i in range(8)}
for i in range(8,72):
    sources[1<<i]=(f'package q{i}\nfunc f{i}(' + ''+'\n').encode()
ids={k:digest(data) for k,data in sources.items()}
labels=ids.copy()
tree=b''
for j,p in enumerate(paths):
    labels[1<<j]=loose(b'blob',sources[1<<j])
    tree+=b'100644 '+p.encode()+b'\0'+bytes.fromhex(labels[1<<j])
tree_id=loose(b'tree',tree)
who=b'Fixture <fixture@example.invalid> 946684800 +0000'
pins=[]
bases=[]
inc=[]
private=8
for i,changed in enumerate(group):
    b=loose(b'commit',b'tree '+tree_id.encode()+b'\nauthor '+who+b'\ncommitter '+who+b'\n\n'+f'base {i}\n'.encode())
    bases.append(b)
    ref=f'row{i}'
    call('new',ref,'--base',b)
    parent=latest(ref)['new_delta_id']
    row={p:1<<j for j,p in enumerate(paths)}
    batch=[]
    for path in sorted(changed):
        key=1<<private
        private+=1
        labels[key]=labels[row[path]]
        batch.append(dict(path=path,expected_digest=ids[row[path]],content=sources[key].decode()))
        row[path]=key
    call('edit',ref,'--expected-delta-id',parent,'--batch','-',data=json.dumps(batch))
    record=latest(ref)
    assert record['old_delta_id']==parent
    pin=record['new_delta_id']
    print(i,parent,pin,b,flush=True)
    pins.append(pin)
    inc.append(row)
    for path in sorted(changed):
        assert json.loads(read(pin,path).stdout)==dict(delta_id=pin,path=path,content=sources[row[path]].decode(),executable=False)
assert private==72
assert len(set(pins))==len(set(bases))==8
cas={p.parent.name+p.name:p for p in (root/'.vepo'/'objects').glob('*/*') if p.is_file()}
print('cas',len(cas),sorted(cas),flush=True)
assert len(cas)==64 and set(cas)=={ids[1<<k] for k in range(8,72)}
objects.update(cas)
trusted={k:p.read_bytes() for k,p in objects.items()}
print('object labels',labels)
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

from plan import ct,best
from ordering import compile_order
import ordering
graph=Counter()
ordering.priority=compile_order(8,2,graph)
print('compiled',graph,ct,flush=True)
import random
orders=[[p] for p in paths]+[paths,paths[::-1]]
expected=[[ids[r[p]] for p in paths] for r in inc]
rng=random.Random(140)
masks=list(range(256))
rng.shuffle(masks)
cases=[masks[i:i+8] for i in range(0,256,8)]
cases+=[[0]*8,[255]*8,[85]*8,[1<<i for i in range(8)]]
modes=['single','blocks','solo','wave','rank','topo']
stats={m:Counter() for m in modes}
cost=Counter()
trace=[]
try:
    with contextlib.ExitStack() as st:
        clients={m:st.enter_context(stream()) for m in modes}
        hot=st.enter_context(stream())
        for t,loss in enumerate(cases):
            removed={expected[i][j] for i,a in enumerate(loss) for j in range(8) if a>>j&1}
            adjust(removed,cost)
            print('case',t,loss,flush=True)
            result={m:gather(pins,paths,expected,orders,clients[m],m) for m in modes}
            observed=[hot(pins,o) for o in orders]
            idx=t%len(orders)
            with stream() as ask:fresh=ask(pins,orders[idx])
            assert fresh['report']==observed[idx]['report']
            assert result['topo']['calls']==len({tuple(q) for h in result['solo']['history'] for q in h})
            assert result['topo']['history']==result['wave']['history']==result['rank']['history']==result['solo']['history']
            for m,z in result.items():
                assert z['reports']==[e['report'] for e in observed],(t,m)
                assert z.get('failed',0)==len(removed)
                if t<32:
                    for f in ('calls','rowcalls','positions','attempts','rx','tx','parses','failed','decisions'):stats[m][f]+=z.get(f,0)
            cost.update(cold=fresh['parses'],warm=sum(e['parses'] for e in observed))
            trace.append(dict(masks=loss,result=result,observed=observed,fresh=fresh))
finally:adjust(set(),cost)
assert stats['rank']['positions']==best(8,0,2)[0]==3774
assert stats['blocks']['positions']==17*256
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
with stream() as ask:
    for j,path in enumerate(paths):
        z=ask(pins,[path])
        assert [o['files'][0]['digest'] for o in z['report']['results']]==[ids[r[path]] for r in inc]
assert stats['topo']['calls']==697
print(stats,cost,ct,calls,requests,occurrences)
output.write_text(json.dumps(dict(trace=trace),separators=(',',':'),sort_keys=True)+'\n')

