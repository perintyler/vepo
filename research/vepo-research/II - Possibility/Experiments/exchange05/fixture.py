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
def emit(**d):
    print(json.dumps(d),flush=True)
def edit(name,old,content):
    v('edit',name,path,'--expected-delta-id',old,'--stdin','-m',name,data=content)
    val=pin(name,content)
    assert read(val)==(val,content)
    emit(name=name,old=old,new=val)
    return val
def writer(name):
    v('new',name,'--author',name)
    return edit(name,pin(name,zero),one)
def merge(name,ids):
    v('compose',*ids,'--as',name,'--fail-on-conflict')
    d,w=read(name)
    assert w in (zero,one)
    assert read(d)==(d,w)
    assert json.loads(v('op','log','--ref',name,'-l','1','--json'))[0]['new_delta_id']==d
    emit(name=name,inputs=ids,new=d,value=int(w==one))
    return d,int(w==one)
m=3
b=writer('anchor')
a=[writer('writer'+str(i)) for i in range(m)]
assert len(set(a+[b]))==m+1
c=[]
for i,d in enumerate(a):
    name='revert'+str(i)
    v('fork',d,name)
    assert pin(name,one)==d
    c.append(edit(name,d,zero))
observed=[]
for s in range(1<<m):
    parents=[b]+[d for i,d in enumerate(a) if s>>i&1]
    h,value=merge('state'+str(s),parents) if s else (b,1)
    assert value==1
    assert b'PossibilityMarkerOne' in v('grep',h,'PossibilityMarkerOne',path)
    row=[]
    for i,d in enumerate(c):
        out,w=merge(f'probe{s}x{i}',[h,d])
        row.append(w)
        assert bool(v('grep',out,'PossibilityMarkerOne',path,ok=(int(not w),)))==bool(w)
    observed.append(row)
flat,w=merge('flat',[a[0],b,c[0]])
bc,_=merge('other',[b,c[0]])
right,z=merge('right',[a[0],bc])
bad='f'*64
v('compose',b,bad,'--as','unavailable',ok=(1,))
fail_log=json.loads(v('op','log','--ref','unavailable','-l','1','--json'))
assert not fail_log
emit(table=observed,flat=w,right=z,unavailable='refused',calls=calls)
assert observed==[[1-(s>>i&1) for i in range(m)] for s in range(1<<m)]
assert w==z==1
