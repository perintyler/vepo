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
            assert occurrences<=25000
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
import zlib
from collections import Counter
from grid import gather,matching

objects={}
def loose(kind,data):
    body=kind+b' '+str(len(data)).encode()+b'\0'+data
    oid=hashlib.sha1(body).hexdigest()
    p=root/'.git'/'objects'/oid[:2]/oid[2:]
    p.parent.mkdir(exist_ok=True)
    with p.open('xb') as f:f.write(zlib.compress(body))
    objects[oid]=p
    return oid
paths=[f'unit{i}.go' for i in range(6)]
group=[{paths[j] for j in s} for s in [(0,1),(0,2),(1,2),(3,4),(3,5),(4,5),(0,),(1,),(2,),(3,),(4,),(5,)]]
from tour import cover
q=len(cover(group,paths))
print('cover',q,cover(group,paths))
sources={1<<i:f'package p\nvar v{i} int\n'.encode() for i in range(24)}
for i in [0,2,7,11,15,21]:sources[1<<i]=f'package p\nfunc f{i}(\n'.encode()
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
private=6
for i,changed in enumerate(group):
    b=loose(b'commit',b'tree '+tree_id.encode()+b'\nauthor '+who+b'\ncommitter '+who+b'\n\n'+f'base {i}\n'.encode())
    bases.append(b)
    ref=f'row{i}'
    call('new',ref,'--base',b)
    parent=latest(ref)['new_delta_id']
    row={p:1<<j for j,p in enumerate(paths)}
    for path in sorted(changed):
        key=1<<private
        private+=1
        labels[key]=labels[row[path]]
        call('edit',ref,path,'--expected-delta-id',parent,'--expected-digest',ids[row[path]],'--stdin',data=sources[key].decode())
        record=latest(ref)
        assert record['old_delta_id']==parent
        pin=record['new_delta_id']
        print(i,path,parent,pin,b,flush=True)
        parent=pin
        row[path]=key
    pins.append(pin)
    inc.append(row)
    for path in sorted(changed):
        assert json.loads(read(pin,path).stdout)==dict(delta_id=pin,path=path,content=sources[row[path]].decode(),executable=False)
assert private==24
assert len(set(pins))==len(set(bases))==12
cas={p.parent.name+p.name:p for p in (root/'.vepo'/'objects').glob('*/*') if p.is_file()}
assert len(cas)==3 and set(cas)<=set(ids.values())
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


orders=[[p] for p in paths]+[paths,paths[::-1]]
full=(1<<12)-1
leaves={p:labels[1<<j] for j,p in enumerate(paths)}
cost=Counter()
layers=[set(bases),{tree_id},set(leaves.values()),set(cas)]
train=[]
try:
    with stream() as ask:
        for t in range(5):
            missing=set().union(*layers[t:])
            adjust(missing,cost)
            results={p:ask(pins,[p]) for p in paths}
            train.append(dict(missing=sorted(missing),results=results))
            errors=Counter(o.get("error") for a in results.values() for o in a['report']['results'])
            print('level',t,len(errors),errors.most_common(5),flush=True)
finally:adjust(set(),cost)
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
print('training',cost,calls,requests,occurrences)
from model import fit,predict
model=fit(train,pins,bases,tree_id,leaves,cas,paths)
cases=[(full,set()),(0,set())]+[(1<<i,set()) for i in range(12)]
cases+=[(full,{k}) for k in sorted(set(cas)|set(leaves.values())|{tree_id})]
cases+=[(full,set(cas)|{leaves[p]}) for p in paths]
cases+=[(0x555,set(cas)),(0xaaa,{tree_id}),(0x8e1,set(cas)|{leaves[paths[1]]}),(full,set())]
import random
rng=random.Random(126)
remaining=sorted(set(objects)-set(bases))
cases += [(rng.randrange(4096),{k for k in remaining if rng.randrange(3)==0}) for _ in range(14)]
stats={m:Counter() for m in ['model','tour','native']}
cost=Counter()
trace=[]
try:
    with contextlib.ExitStack() as st:
        clients={m:st.enter_context(stream()) for m in stats}
        hot=st.enter_context(stream())
        for t,(a,loss) in enumerate(cases):
            removed={b for i,b in enumerate(bases) if not a>>i&1}|loss
            adjust(removed,cost)
            print('case',t,a,sorted(loss),flush=True)
            result=dict(model=predict(model,pins,bases,tree_id,leaves,paths,orders,clients['model']))
            for m in ('tour','native'):
                result[m]=gather(pins,bases,inc,ids,orders,clients[m],m,group,labels,tree_id)
            observed=[hot(pins,o) for o in orders]
            idx=t%len(orders)
            with stream() as ask:fresh=ask(pins,orders[idx])
            assert fresh['report']==observed[idx]['report']
            oracle=12+(max(0,6-a.bit_count()) if a and tree_id not in loss else 0)
            for m,z in result.items():
                assert z['reports']==[e['report'] for e in observed],(m,t)
                if m=='model':assert z['probes']==oracle,(t,z['probes'],oracle)
                for k in ['probes','calls','parses']:stats[m][k]+=z[k]
                stats[m]['max_calls']=max(stats[m]['max_calls'],z['calls'])
            cost.update(cold=fresh['parses'],warm=sum(e['parses'] for e in observed),oracle=oracle)
            trace.append(dict(active=a,missing=sorted(loss),result=result,observed=observed,fresh=fresh,oracle=oracle))
finally:adjust(set(),cost)
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
with stream() as ask:
    for p in paths:assert ask(pins,[p])['report']==train[-1]['results'][p]['report']
print(stats,cost,calls,requests,occurrences)
output.write_text(json.dumps(dict(train=train,trace=trace),separators=(',',':'),sort_keys=True)+'\n')

