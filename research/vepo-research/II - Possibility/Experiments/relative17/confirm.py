from model import *
import os,subprocess as sp
data=json.loads((here/'answers.json').read_bytes())
baseline=json.loads((here/'stress.json').read_bytes())
weights,entries=next((w,e) for w,e in baseline if e[0][1]!=e[2][1])
old,new,scopes,g,rules,table,expand=instance(sys.argv[1])
rootpath=Path(sys.argv[2]).resolve()
assert rootpath.parent==Path(os.environ['TMPDIR']).resolve() and rootpath.name.startswith('possibility-relative-')
env=os.environ.copy()
for key in ('VEPO_SLOT','VEPO_SLOT_DIR','VEPO_LEASE_SOCK','VEPO_BASE_OID','VEPO_DELTA','VEPO_TASK'):
    env.pop(key,None)
def v(*args,stdin=None):
    return sp.check_output(['vepo','-C',str(rootpath),*args],cwd=rootpath,env=env,input=stdin)
head=sys.argv[3]
assert json.loads(v('op','log','--ref','syntaxprojection','-l','1','--json'))[0]['new_delta_id']==head
paths={(p,m):target for p,m,target,h in json.loads((here/'files.json').read_bytes())}
checker=direct(old,new)
for j in (0,2):
    m=entries[j][1]
    files=expand(m)
    assert checker(files)
    sel=sorted(selections(scopes,m))
    for key in sel:
        assert files.get(key[0],b'')==v('read',head,paths[key])==table[key]
    req=dict(deltas=[head],paths=[paths[key] for key in sel])
    src=v('syntax','--stream',stdin=json.dumps(req).encode()+b'\n')
    Path(sys.argv[4],f'witness{j}.json').write_bytes(src)
    answer=json.loads(src)
    row,=answer['report']['results']
    assert row['delta_id']==head and row['status'] in ('parse_error','clean')
    assert len(row['files'])==len(sel)
    eligible_failures=[]
    other=[]
    for k,receipt in zip(sel,row['files']):
        assert receipt['path']==paths[k] and not receipt['executable'] and receipt['language']=='Rust'
        assert bool(receipt['issue'])!=next(b for p,t,b in data['labels'] if (p,t)==k)
        if receipt['issue']:
            (eligible_failures if k[0] in data['eligible'] else other).append(k)
    assert bool(eligible_failures)==(j==0)
    print(m,entries[j][0],len(sel),answer['parses'],eligible_failures,'other',len(other))
