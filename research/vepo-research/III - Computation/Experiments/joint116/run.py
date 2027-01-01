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
    assert calls<180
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
            assert occurrences<=9000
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
for j in range(4):files[f'p{j}.go']=f'package p\nvar q{j} int\n'.encode()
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
assert len(objects)==11 and base in objects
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


from client import collect,f,choose,joint
names=list(files)
reg={p:digest(src) for p,src in files.items()}
shared=[base,'780809f515acdc0103d8c6cf9223ff1c6060864c']
orders=[[p] for p in names]+[names,names[::-1],names[::2]]
modes=['single','all','fixed','joint','defer']
score={m:Counter() for m in modes}
maxima={m:Counter() for m in modes}
cost=Counter()
events=[]
try:
    with contextlib.ExitStack() as st:
        warm=st.enter_context(stream())
        readers={m:st.enter_context(stream()) for m in modes}
        masks=[i for i in range(128) if i.bit_count()<=3]+[128,0]
        for t,mask in enumerate(masks):
            absent={reg[p] for i,p in enumerate(names) if mask>>i&1}
            if mask==128:absent.add(base)
            adjust(absent,cost)
            actual={m:collect(pin,reg,shared,orders,readers[m],m) for m in modes}
            expected=[warm([pin],o) for o in orders]
            with stream() as cold:fresh=cold([pin],orders[t%len(orders)])
            assert fresh['report']==expected[t%len(orders)]['report']
            for m,a in actual.items():
                assert a['reports']==[e['report'] for e in expected],(t,m,a)
                if t<64:
                    for key in ('calls','sent','attempts','parses'):
                        score[m][key]+=a[key]
                        maxima[m][key]=max(maxima[m][key],a[key])
            cost['native_parses']+=sum(e['parses'] for e in expected)
            cost['cold_parses']+=fresh['parses']
            events.append(dict(mask=mask,actual=actual,expected=expected,fresh=fresh))
finally:adjust(set(),cost)
for m in modes:print(m,score[m],maxima[m])
assert maxima['joint']['sent']==maxima['defer']['sent']==13<maxima['fixed']['sent']
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
for path,src in files.items():assert json.loads(read(pin,path).stdout)['content'].encode()==src
output.write_text(json.dumps(events,sort_keys=True,separators=(',',':'))+'\n')
print('calls requests occurrences',calls,requests,occurrences,cost)
assert maxima['joint']['attempts']==10
print('joint states',joint.plan.cache_info(),joint.steps)
print('plan cache',f.cache_info(),choose.cache_info())
