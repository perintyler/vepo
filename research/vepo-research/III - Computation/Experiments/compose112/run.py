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
            assert occurrences<=2200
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
objects={}
files={'case.go':b'package p\nvar x int\n','broken.go':b'package p\nfunc g(\n','another.go':b'package p\nvar y = )\n'}
pin=parent
for path,src in files.items():
    call('edit','left',path,'--expected-delta-id',pin,'--expected-digest','<missing>','--stdin',data=src.decode())
    rec=latest('left')
    assert rec['old_delta_id']==pin
    pin=rec['new_delta_id']
for path,src in files.items():
    assert json.loads(read(pin,path).stdout)==dict(delta_id=pin,path=path,executable=False,content=src.decode())
    d=digest(src)
    objects[d]=root/'.vepo'/'objects'/d[:2]/d[2:]
for obj in sorted((root/'.git'/'objects').glob('??/*')):
    objects[obj.parent.name+obj.name]=obj
assert len(objects)==7 and base in objects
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

from itertools import permutations
allpaths=list(files)
orders=[list(p) for k in range(1,4) for p in permutations(allpaths,k)]
lookup={p:digest(src) for p,src in files.items()}
git=[base,'780809f515acdc0103d8c6cf9223ff1c6060864c']
universe=git+list(lookup.values())
assert len(set(universe))==5 and all(k in objects for k in universe)
def deps(paths):return git+[lookup[p] for p in paths]
def available(row):
    return row['report']['results'][0]['status']!='unavailable'
def learn(training,cost):
    failures={}
    with stream() as ask:
        suffix=set(universe)
        for k in universe:
            if k in git:adjust(suffix,cost)
            elif k==universe[2]:adjust(suffix,cost)
            path=next((p for p,v in lookup.items() if k==v),allpaths[0])
            row=ask([pin],[path])
            training.append(dict(held=sorted(held),paths=[path],row=row))
            assert not available(row) and k in row['report']['results'][0]['error']
            failures[k]=row['report']
            if k in git:suffix.remove(k)
        adjust(set(),cost)
        row=ask([pin],allpaths)
        training.append(dict(held=[],paths=allpaths,row=row))
        assert available(row)
        f=row['report']['results'][0]['files']
        assert [r['path'] for r in f]==allpaths
        assert all(r['digest']==lookup[r['path']] for r in f)
        return failures,{r['path']:r for r in f}
def replay(paths,failures,success,cost):
    for k in deps(paths):
        cost['probes']+=1
        try:raw=objects[k].read_bytes()
        except FileNotFoundError:
            cost['missing']+=1
            return failures[k]
        cost['encoded']+=len(raw)
        assert raw==trusted[k]
    rows=[success[p] for p in paths]
    cost['output_files']+=len(rows)
    status='parse_error' if any(f['issue'] is not None for f in rows) else 'clean'
    return dict(tool='tree-sitter',results=[dict(delta_id=pin,draft=None,status=status,files=rows)])
train=Counter()
ind=Counter()
test=Counter()
training=[]
baseline=[]
trace=[]
try:
    bad,good=learn(training,train)
    for e in training:train.update(calls=1,paths=len(e['paths']),parses=e['row']['parses'])
    print('training',train,flush=True)
    with stream() as ask:
        for paths in orders:
            absent=set(universe)
            tape=[]
            while True:
                adjust(absent,ind)
                row=ask([pin],paths)
                tape.append(dict(absent=sorted(absent),row=row))
                ind.update(calls=1,paths=len(paths),parses=row['parses'])
                if available(row):
                    assert row['report']==replay(paths,bad,good,Counter())
                    break
                names=[k for k in absent if k in row['report']['results'][0]['error']]
                assert len(names)==1
                k=names[0]
                assert bad[k]==row['report']
                absent.remove(k)
            adjust(set(),ind)
            baseline.append(dict(paths=paths,tape=tape))
    print('independent',ind,flush=True)
    with stream() as warm:
        for n in range(32):
            mask=n^(n>>1)
            absent={k for j,k in enumerate(universe) if mask>>j&1}
            adjust(absent,test)
            for i,paths in enumerate(orders):
                prediction=replay(paths,bad,good,test)
                row=warm([pin],paths)
                test.update(calls=1,paths=len(paths),warm=row['parses'])
                test[row['report']['results'][0]['status']]+=1
                assert prediction==row['report'],(mask,paths,prediction,row)
                extra=None
                if i==n%15 or mask==0 or (i==14 and mask in (1,2,4,8,16,31)):
                    with stream() as fresh:extra=fresh([pin],paths)
                    assert extra['report']==prediction
                    test.update(cold=extra['parses'],fresh=1,fresh_paths=len(paths))
                trace.append(dict(absent=sorted(absent),paths=paths,row=row,extra=extra,prediction=prediction))
    adjust(set(),test)
finally:adjust(set(),Counter())
print('replay',test,flush=True)
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
for path,src in files.items():assert json.loads(read(pin,path).stdout)['content'].encode()==src
output.write_text(json.dumps(dict(training=training,baseline=baseline,trace=trace),sort_keys=True,indent=1)+'\n')
print('calls requests occurrences',calls,requests,occurrences)
