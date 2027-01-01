from pathlib import Path
import subprocess as sp,sys,os,json,hashlib,shutil,tempfile
base=Path(__file__).resolve().parent
root=base.parent
seed=(root/'clockcase.id').read_text().strip()
prefix='three.psur2dmR-rawpaths-'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(k,v):(base/(k+'.json')).write_text(json.dumps(v,indent=1))
def read(k):return json.loads((base/(k+'.json')).read_bytes())
def cli(*args,data=None):return sp.check_output([root/'union',*args],input=data)
def head(tag):
    rows=json.loads(cli('op','log','--ref',tag,'-l','1','--json'))
    return rows[0]['new_delta_id']if rows else None
def files(d):
    return {str(p.relative_to(d)):p.read_bytes() for p in sorted(d.rglob('*')) if p.is_file()}
original=files(base/'base')
def inspect(pin,items):
    records={}
    for p,b in items.items():
        row=json.loads(cli('read',pin,p,'--json'))
        assert row['path']==p and row['delta_id']==pin and row['content'].encode()==b and row['executable']==p.startswith('scripts/'),p
        records[p]=dict(sha=sha(b),size=len(b),executable=row['executable'])
    return dict(pin=pin,files=records)
def write(name,changes):
    tag=prefix+name
    if not head(tag):cli('fork',seed,tag)
    if head(tag)==seed:
        data=json.dumps([dict(path=p,content=b.decode())for p,b in changes.items()]).encode()
        cli('edit',tag,'--expected-delta-id',seed,'--batch','-',data=data)
    return inspect(head(tag),{**original,**changes})
def submitted(k):return files(base/'submissions'/k)
def bind():
    rows={'base':inspect(seed,original)}
    for a in 'abcd':rows[a]=write(a,submitted(a))
    for a in 'ab':
        for b in 'cd':
            tag=prefix+a+b
            if not head(tag):cli('compose',rows[a]['pin'],rows[b]['pin'],'--as',tag,'--fail-on-conflict')
            assert '0 conflicts)' in cli('diff',head(tag)).decode().splitlines()[0]
            rows[a+b]=inspect(head(tag),{**original,**submitted(a),**submitted(b)})
    save('receipts',rows)
    batch=[dict(deltas=[r['pin']],tag=k,paths=[p for p in original if not p.endswith('.sh')])for k,r in rows.items()]
    sys.path.insert(0,str(root))
    from audit import collect
    for runner in ['count0','countchecked','countunion']:
        data=list(collect(runner,batch));save(runner,data);print(runner,[x['n']for x in data])
if __name__=='__main__':bind()
