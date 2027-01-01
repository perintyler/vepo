from build import *
from itertools import combinations
import random
sys.path.insert(0,str(root))
authors=['general',*mods]
members={'general':['general'],'specialists':list(mods),'all':authors.copy()}
for n in (1,2):
    for combo in combinations(sorted(mods),n):members['add'+''.join(combo)]=['general',*combo]
if replicate:
    authors.extend(['PB','QR'])
    members['pairs']=['PB','QR']
def path(k,c):return 'scripts/test_extra_'+c+'_'+('main'if k=='general'else 'pair' if len(k)>1 else 'other')+'.py'
def submitted(k):
    return {path(k,c):(base/'submissions'/k/('test_extra_'+c+'.py')).read_bytes()for c in (mods if k=='general'else k)}
def inspect(pin,files):
    summary={}
    for f,raw in files.items():
        v=json.loads(cli('read',pin,f,'--json'))
        assert v['delta_id']==pin and v['path']==f and not v['executable'] and v['content'].encode()==raw
        summary[f]=dict(sha=sha(raw),size=len(raw))
    return dict(pin=pin,files=summary)
prefix='three.psur2dmR-wave8-bound-'+('replication-' if replicate else '')
def pinfiles(k,files):
    tag=prefix+k
    if not head(tag):cli('fork',seed,tag)
    if head(tag)==seed:
        batch=[dict(path=f,content=b.decode(),expected_digest='<missing>')for f,b in files.items()]
        cli('edit',tag,'--batch','-','--expected-delta-id',seed,data=json.dumps(batch).encode())
    return inspect(head(tag),files)
def collect_all():
    from audit import collect
    receipts={}
    rows=[]
    def add(k,info):
        receipts[k]=info
        cs=sorted({p.split('_')[-2] for p in info['files']})
        rows.append(dict(tag=k,paths=[source(c)for c in cs]+sorted(info['files']),deltas=[info['pin']]))
    for k in authors:
        add(k,pinfiles(k,submitted(k)))
    for k,people in members.items():
        if len(people)==1:continue
        tag=prefix+k
        if not head(tag):
            cli('compose',*[receipts[x]['pin']for x in people],'--as',tag,'--fail-on-conflict')
        pin=head(tag)
        assert '0 conflicts)'in cli('diff',pin).decode().splitlines()[0]
        add(k,inspect(pin,{f:raw for p in people for f,raw in submitted(p).items()}))
    save(base/'receipts.json',receipts);save(base/'batch.json',rows)
    for runner in ['count0','countchecked','countunion']:
        out=list(collect(runner,rows))
        save(base/(runner+'.json'),out)
        print(runner,[r['n']for r in out])
    payload=''.join(json.dumps(dict(paths=r['paths'],deltas=r['deltas']))+'\n'for r in rows)
    save(base/'reports.json',[json.loads(s)for s in cli('syntax','--stream',data=payload.encode()).splitlines()])
def blind():
    keys=[(k,c)for k in authors for c in (mods if k=='general'else k)]
    random.Random(8441 if replicate else 37263).shuffle(keys)
    key={}
    folder=base/'review';folder.mkdir(exist_ok=True)
    for i,(k,c) in enumerate(keys):
        name=f't{i}_{c}'
        (folder/(name+'.py')).write_bytes(submitted(k)[path(k,c)])
        key[name]=[k,c]
    save(base/'key.json',key)
if __name__=='__main__':
    blind()
    collect_all()
