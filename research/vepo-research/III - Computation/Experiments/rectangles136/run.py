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
            assert occurrences<=24000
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
paths=[f'unit{i}.go' for i in range(4)]
group=[set(paths) for _ in range(6)]
sources={1<<i:f'package p\nvar v{i} int\n'.encode() for i in range(4)}
for i in range(4,28):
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
private=4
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
assert private==28
assert len(set(pins))==len(set(bases))==6
cas={p.parent.name+p.name:p for p in (root/'.vepo'/'objects').glob('*/*') if p.is_file()}
print('cas',len(cas),sorted(cas),flush=True)
assert len(cas)==24 and set(cas)=={ids[1<<k] for k in range(4,28)}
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
leaves=[labels[1<<j] for j in range(4)]
cases=[(63,{k for j,k in enumerate(leaves) if m>>j&1},False) for m in range(16)]
cases+=[(a,set(),False) for a in [0,1,2,4,8,16,32,21,42]]
cases+=[(63,{tree_id},False),(21,{tree_id},False)]
for rev in [False,True]:
    for j,k in enumerate(leaves):
        source=ids[inc[0][paths[j]]]
        cases.extend([(63,{k,source},rev),(63,{source},rev)])
cases+=[(63,set(cas),False),(21,set(cas)|set(leaves[1:]),False),(63,set(),False)]
cases.extend([(1, set(leaves),False),(0,set(leaves),False),(32,set(leaves),False),(63,set(cas)|set(leaves),True)])
modes=['full','skip','columns','retry','leader','gate']
stats={m:Counter() for m in modes}
cost=Counter()
trace=[]
expected=[[ids[r[p]] for p in paths] for r in inc]
try:
    with contextlib.ExitStack() as st:
        clients={m:st.enter_context(stream()) for m in modes}
        hot=st.enter_context(stream())
        for t,(a,loss,rev) in enumerate(cases):
            removed={b for i,b in enumerate(bases) if not a>>i&1}|loss
            adjust(removed,cost)
            print('case',t,a,sorted(loss),rev,flush=True)
            ps=pins[::-1] if rev else pins
            bs=bases[::-1] if rev else bases
            result={str(m):gather(ps,bs,tree_id,leaves,paths,orders,clients[m],m,expected[::-1] if rev else expected) for m in modes}
            observed=[hot(ps,o) for o in orders]
            idx=t%len(orders)
            with stream() as ask:fresh=ask(ps,orders[idx])
            assert fresh['report']==observed[idx]['report']
            n=a.bit_count()
            h=len(set(leaves)-loss)
            oracle=6 if not n or tree_id in loss else (6-n+n*h+4-h if h else 6-n+max(n,4))
            for m in modes:
                z=result[str(m)]
                assert z['reports']==[e['report'] for e in observed],(m,t)
                if t<16 and m=='leader':
                    r=4-h
                    assert z['calls']<=r+2
                    assert z['probes']==6*h+r+(r*4-r*(r+1)//2)+(5 if not h else 0)
                for field in ['probes','calls','parses','tx','rx','attempts','late']:stats[m][field]+=z[field]
                stats[m]['max_calls']=max(stats[m]['max_calls'],z['calls'])
            cost.update(cold=fresh['parses'],warm=sum(e['parses'] for e in observed),oracle=oracle)
            trace.append(dict(active=a,missing=sorted(loss),reverse=rev,result=result,observed=observed,fresh=fresh,oracle=oracle))
finally:adjust(set(),cost)

assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
with stream() as ask:
    for j,path in enumerate(paths):
        z=ask(pins,[path])
        assert z['report']==trace[0]['observed'][j]['report']
        assert [o['files'][0]['digest'] for o in z['report']['results']]==[ids[r[path]] for r in inc]
print(stats,cost,calls,requests,occurrences)
output.write_text(json.dumps(dict(trace=trace),separators=(',',':'),sort_keys=True)+'\n')

