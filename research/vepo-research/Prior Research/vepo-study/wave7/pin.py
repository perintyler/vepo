from matrix import *
seed=(root/'context.id').read_text().strip()
def cli(*args,payload=None):
    return sp.check_output([root/'union',*args],input=payload)
def pin(key):
    tag='three.psur2dmR-wave7-'+key
    directory=base/key
    def head():
        log=json.loads(cli('op','log','--ref',tag,'-l','1','--json'))
        return log[0]['new_delta_id']if log else None
    if head()is None:cli('fork',seed,tag)
    paths={'research/diagnosis/'+p.name:p.read_bytes()for p in sorted(directory.iterdir())if p.suffix in ('.md','.py')}
    if head()==seed:
        changes=[dict(path=p,content=data.decode(),expected_digest='<missing>')for p,data in paths.items()]
        cli('edit',tag,'--batch','-','--expected-delta-id',seed,payload=json.dumps(changes).encode())
    target=head()
    for path,data in paths.items():
        row=json.loads(cli('read',target,path,'--json'))
        assert row['content'].encode()==data and row['delta_id']==target and not row['executable'] and row['path']==path
    report=json.loads(cli('syntax','--delta',target,'--json',*[p for p in paths if p.endswith('.py')]))
    r=report['results'][0]
    assert r['status']=='clean' and r['delta_id']==target
    write(base/(key+'.pin.json'),dict(revision=target,seed=seed,files={k:digest(v)for k,v in paths.items()},syntax=report))
    print(key,target)
    if key=='final':(root/'diagnosis.id').write_text(target+'\n')
if __name__=='__main__':
    for arg in sys.argv[1:]:pin(arg)
