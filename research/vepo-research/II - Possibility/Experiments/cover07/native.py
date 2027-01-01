from pathlib import Path
import tempfile,subprocess as sp,json,os,sys
base='d6036f206787580a4b0f6d8548b43e1579589ecf'
assert sp.check_output(['git','rev-parse','HEAD']).decode().strip()==base
assert Path.cwd().name=='slot-23'
repo=Path(tempfile.mkdtemp(prefix='possibility-05-',dir=os.environ['TMPDIR'])).resolve()
assert '.vepo' not in repo.parts and repo!=Path.cwd()
env=os.environ.copy()
for k in ('VEPO_SLOT','VEPO_SLOT_DIR','VEPO_LEASE_SOCK','VEPO_BASE_OID','VEPO_DELTA','VEPO_TASK'):
    env.pop(k,None)
def git(*args):
    return sp.check_output(['git','-C',str(repo),*args],env=env)
git('init','-q')
git('fetch','--quiet','--depth=1','--no-tags',Path.cwd().as_uri(),base)
git('update-ref','HEAD',base)
assert git('rev-parse','HEAD').decode().strip()==base
assert Path(git('rev-parse','--show-toplevel').decode().strip()).resolve()==repo
print(repo,file=sys.stderr)
path='README.md'
zero=git('show',base+':'+path)
one=b'PossibilityMarkerOne\n'
assert one not in zero
calls=0
def v(*args,data=None,ok=(0,)):
    global calls
    calls+=1
    assert calls<=500
    p=sp.run(['vepo','-C',str(repo),*args],cwd=repo,env=env,input=data,capture_output=True)
    if p.returncode not in ok:
        raise RuntimeError((args,p.returncode,p.stdout[:300],p.stderr[:300]))
    return p.stdout
v('init')
assert (repo/'.vepo').is_dir()
def read(target):
    obj=json.loads(v('read',target,path,'--json'))
    return obj['delta_id'],obj['content'].encode()
def pin(name,content):
    d,w=read(name)
    assert w==content and len(d)==64
    assert json.loads(v('op','log','--ref',name,'-l','1','--json'))[0]['new_delta_id']==d
    return d
from cover import project,solve
here=Path(__file__).resolve().parent
sys.path.append(str(here.parent/'cut01'))
from test_interval import real
blocks=[(i,z.splitlines(True),o.splitlines(True)) for i,(z,o) in enumerate(real())]
ranks=[231,408,482]
ids,profiles,_=project(12,blocks,ranks)
selected,_,_=solve(ids,profiles,4)
targets=[4095^(1<<i) for i in range(12)]
name='rankcoverage'
v('new',name)
old=pin(name,zero)
batch=[]
for x in list(selected)+targets:
    raw=b''.join(word for i,z,o in blocks for word in (o if x>>i&1 else z))
    batch.append(dict(path=f'projection/{x}.txt',content=raw.decode(),expected_digest='<missing>'))
print('original',old,flush=True)
v('edit',name,'--batch','-','--expected-delta-id',old,data=json.dumps(batch).encode())
d=pin(name,zero)
print('saved',d,flush=True)
queried=set()
for x,item in zip(list(selected)+targets,batch):
    lines=item['content'].encode().splitlines(True)
    assert v('read',d,item['path'])==item['content'].encode()
    for r in ranks:
        w=v('read',d,item['path'],'--lines',f'{r}:{r}')
        assert w==(lines[r-1] if r<=len(lines) else b'')
        if not w:
            continue
        if x in selected:
            queried.add((r,w))
        else:
            assert (r,w) in queried
    print(x,len(lines))
assert set(ids)<=queried
print('verified',len(batch),len(batch)*len(ranks),len(ids),len(queried),calls)
