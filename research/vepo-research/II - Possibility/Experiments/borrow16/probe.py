from pathlib import Path
import tempfile,subprocess as sp,json,os,sys
base='d6036f206787580a4b0f6d8548b43e1579589ecf'
assert sp.check_output(['git','rev-parse','HEAD']).decode().strip()==base
assert Path.cwd().name=='slot-23'
repo=Path(tempfile.mkdtemp(prefix='possibility-borrow-',dir=os.environ['TMPDIR'])).resolve()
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
    assert calls<=80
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
cases=[
    ('raw','u8','_', '&raw'),('item','u8','_', '&item'),
    ('raw','u8','_: &u8','&raw'), ('raw','u8','_', '&(raw)'),
    ('raw','u8','_', '&r#raw'),('raw','u8','_', '& raw'),
    ('raw','u8','_', '&\nraw'),('raw','[u8;1]','_', '&raw[0]'),
    ('raw','u8','_', '&raw const raw'),('raw','u8','_', '&'),
    ('r#type','u8','_', '&r#type'),('item','u8','_: &bool','&item')]
batch=[]
for i,(var,ty,pat,expr) in enumerate(cases):
    text=f'pub fn f({var}: {ty}) {{ let {pat} = {expr}; }}\n'
    batch.append(dict(path=f'test{i}.rs',content=text,expected_digest='<missing>'))
name='tinyborrow'
v('new',name)
parent=pin(name,zero)
print('parent',parent,flush=True)
v('edit',name,'--expected-delta-id',parent,'--batch','-',data=json.dumps(batch).encode())
head=pin(name,zero)
print('saved',head,flush=True)
lines=b''.join(json.dumps(dict(paths=[c['path']],deltas=[head])).encode()+b'\n' for c in batch)
results=v('syntax','--stream',data=lines).splitlines()
assert len(results)==len(batch)
print(sp.check_output(['rustc','--version']).decode().strip())
for i,(c,r) in enumerate(zip(batch,results)):
    data=json.loads(v('read',head,c['path'],'--json'))
    assert data['content']==c['content'] and data['delta_id']==head and not data['executable']
    check=json.loads(r)
    single,=check['report']['results']
    assert single['status'] in ('clean','parse_error') and single['delta_id']==head
    receipt,=single['files']
    assert receipt['path']==c['path'] and receipt['language']=='Rust'
    p=sp.run(['rustc','--crate-name',f'probe{i}','--edition=2021','--crate-type=lib','--emit=metadata','-o',str(repo/f'p{i}.rmeta'),'-'],input=c['content'].encode(),cwd=repo,capture_output=True)
    assert p.returncode in (0,1)
    print(json.dumps([c,check,p.returncode,p.stderr.decode()]),flush=True)
print('calls',calls)
