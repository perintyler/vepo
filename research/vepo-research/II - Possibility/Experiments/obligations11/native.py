from pathlib import Path
import tempfile,subprocess as sp,json,os,sys
base='d6036f206787580a4b0f6d8548b43e1579589ecf'
assert sp.check_output(['git','rev-parse','HEAD']).decode().strip()==base
assert Path.cwd().name=='slot-23'
repo=Path(tempfile.mkdtemp(prefix='possibility-obligations-',dir=os.environ['TMPDIR'])).resolve()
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
    assert calls<=242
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
from source import *
import zlib
root=sys.argv[1]
here=Path(__file__).resolve().parent
index=json.loads((here/'sources.json').read_bytes())
old,new=map(lambda ref:fetch(index,root,ref),(pins[0],pins[2]))
blocks,gains=make(old,new)
record=json.loads(zlib.decompress((here/'02hunk.z').read_bytes()))
assert record['gains']==gains
chosen=assemble(blocks,-record['opt'][2])
assert {p:hashlib.sha256(b).hexdigest() for p,b in chosen.items()}==record['selected_files']
name='lexicalwinner'
v('new',name)
parent=pin(name,zero)
print('parent',parent,flush=True)
batch=[dict(path='projection/'+p+'.txt',content=b.decode(),expected_digest='<missing>') for p,b in sorted(chosen.items())]
assert len(batch)<220 and sum(map(len,chosen.values()))<10*1024**2
v('edit',name,'--batch','-','--expected-delta-id',parent,data=json.dumps(batch).encode())
head=pin(name,zero)
print('saved',head,flush=True)
assert set(v('ls',head,'projection').decode().splitlines())=={t['path'] for t in batch}
back={}
for p in sorted(chosen):
    target='projection/'+p+'.txt'
    item=json.loads(v('read',head,target,'--json'))
    assert item['path']==target and item['delta_id']==head and not item['executable']
    back[p]=item['content'].encode()
    assert back[p]==chosen[p]
assert direct(old,new)(back)
print('verified files bytes calls',len(back),sum(map(len,back.values())),calls)
