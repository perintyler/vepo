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
            assert occurrences<=560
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
files={'case.go':b'package p\nvar x int\n','broken.go':b'package p\nfunc g(\n'}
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
assert len(objects)==6 and base in objects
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
def learn(paths,ask,training,cost):
    absent=set(objects)
    rules=[]
    while True:
        adjust(absent,cost)
        row=ask([pin],paths)
        training.append(dict(absent=sorted(absent),row=row))
        outcome=row['report']['results'][0]
        if outcome['status']!='unavailable':
            assert outcome['status']=='parse_error'
            adjust(set(),cost)
            return rules,row['report']
        names=[k for k in absent if k in outcome['error']]
        assert len(names)==1,(names,outcome)
        key=names[0]
        rules.append((key,row['report']))
        absent.remove(key)
def predict(rules,success,cost):
    for key,report in rules:
        cost['check']+=1
        try:raw=objects[key].read_bytes()
        except FileNotFoundError:
            cost['absent']+=1
            return report
        cost['stored']+=len(raw)
        assert raw==trusted[key]
    return success
runs=[]
try:
    for paths in [list(files),list(reversed(files))]:
        setup=Counter()
        score=Counter()
        training=[]
        test=[]
        with stream() as ask:rules,success=learn(paths,ask,training,setup)
        print(paths,'order',[x for x,_ in rules],setup,flush=True)
        with stream() as warm:
            for m in range(64):
                mask=m^(m>>1)
                removed={key for j,key in enumerate(objects) if mask>>j&1}
                adjust(removed,score)
                replay=predict(rules,success,score)
                hot=warm([pin],paths)
                with stream() as cold:fresh=cold([pin],paths)
                test.append(dict(removed=sorted(removed),replay=replay,hot=hot,fresh=fresh))
                assert replay==hot['report']==fresh['report'],test[-1]
                score['warm_parses']+=hot['parses']
                score['fresh_parses']+=fresh['parses']
                score[replay['results'][0]['status']]+=1
        adjust(set(),score)
        print('score',score,flush=True)
        runs.append(dict(paths=paths,training=training,test=test,setup=dict(setup),score=dict(score)))
finally:adjust(set(),Counter())
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
for path,src in files.items():
    assert json.loads(read(pin,path).stdout)['content'].encode()==src
output.write_text(json.dumps(runs,sort_keys=True,indent=1)+'\n')
print('calls requests occurrences',calls,requests,occurrences)
