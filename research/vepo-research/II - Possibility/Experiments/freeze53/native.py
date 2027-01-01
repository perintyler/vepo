from pathlib import Path
import tempfile,subprocess as sp,json,os,sys
base='d6036f206787580a4b0f6d8548b43e1579589ecf'
assert sp.check_output(['git','rev-parse','HEAD']).decode().strip()==base
assert Path.cwd().name=='slot-23'
repo=Path(tempfile.mkdtemp(prefix='possibility-relative-',dir=os.environ['TMPDIR'])).resolve()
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
    assert calls<=420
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
import hashlib,contextlib
from collections import Counter
assert sp.check_output(['vepo','--version']).decode().strip()=='vepo 0.1.0 (2bb27f6, clean)'
src,out=map(Path,sys.argv[1:])
keys=json.loads((src/'keys.json').read_text())
table={}
for i,(frame,p,m,digest) in enumerate(keys):
    data=(src/str(i)).read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest
    table[i]=data
assert len(table)<=350 and sum(map(len,table.values()))<=18*1024**2
name='syntaxprojection'
v('new',name)
head=pin(name,zero)
print('parent',head,flush=True)
paths={key:f'variants/{j:03}.rs' for j,key in enumerate(sorted(table))}
def save(items,expected):
    v('edit',name,'--batch','-','--expected-delta-id',expected,data=json.dumps(items,ensure_ascii=False).encode())
    result=pin(name,zero)
    print('saved',result,flush=True)
    return result
batch=[]
size=0
for key,target in paths.items():
    raw=table[key]
    batch.append(dict(path=target,content=raw.decode(),expected_digest='<missing>'))
    size+=len(raw)
    if size>=3*1024**2:
        head=save(batch,head)
        batch=[]
        size=0
if batch: head=save(batch,head)
assert set(v('ls',head,'variants').decode().splitlines())==set(paths.values())
for key,target in paths.items():
    entry=json.loads(v('read',head,target,'--json'))
    assert entry['delta_id']==head and entry['path']==target and not entry['executable']
    assert entry['content'].encode()==table[key]
(out/'files.json').write_text(json.dumps([r+[paths[i]] for i,r in enumerate(keys)],indent=1))
print('fixture',head,'calls',calls,flush=True)
count=Counter()
receipts={}
@contextlib.contextmanager
def session(arm):
    proc=sp.Popen(['vepo','-C',str(repo),'syntax','--stream'],env=env,cwd=repo,
                  stdin=sp.PIPE,stdout=sp.PIPE)
    def ask(keys):
        if not keys: return {}
        assert count['paths']+len(keys)<=750
        assert count[arm+' requests']<30
        req=dict(paths=[paths[k] for k in keys],deltas=[head])
        proc.stdin.write(json.dumps(req).encode()+b'\n')
        proc.stdin.flush()
        line=proc.stdout.readline()
        with (out/'receipts.jsonl').open('ab') as log:
            log.write(json.dumps([arm,req,line.decode()]).encode()+b'\n')
        data=json.loads(line)
        count['paths']+=len(keys)
        count[arm+' requests']+=1
        count[arm+' parses']+=data['parses']
        count[arm+' paths']+=len(keys)
        row,=data['report']['results']
        assert row['delta_id']==head and row['status'] in ('clean','parse_error'),row
        assert len(row['files'])==len(keys)
        result={}
        for key,r in zip(keys,row['files']):
            assert r['path']==paths[key] and r['language']=='Rust' and not r['executable']
            assert receipts.setdefault(key,r)==r
            result[key]=r['issue'] is None
        assert all(result.values())==(row['status']=='clean')
        return result
    try:
        yield ask
    finally:
        proc.stdin.close()
        proc.stdout.close()
        assert proc.wait()==0
with session('eager') as ask:
    for i in range(0,len(table),16):
        ask(list(range(i,min(i+16,len(table)))))
assert set(receipts)==set(table)
print('eager',count,flush=True)
labels=[int(receipts[i]['issue'] is not None) for i in range(len(table))]
(out/'labels.json').write_text(json.dumps(labels))
# Cold replay all keys for deterministic comparison, including every witness key.
with session('verify') as ask:
    order=list(reversed(range(len(table))))
    for i in range(0,len(table),16):
        ask(order[i:i+16])
assert count['eager requests']+count['verify requests']<=60
print('verified',head,count,'calls',calls,'issues',sum(labels))
