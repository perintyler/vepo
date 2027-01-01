from analysis import analysis,all_tests,stage,good,passed
from assemble import *
from replay import run
from forecast import experiment

def product():
    pin=read('product')
    assert pin['pin']==(root/'portfolio.id').read_text().strip()
    folder=base/'final'
    assert pin['files']=={'research/portfolio/'+p.name:dict(size=p.stat().st_size,sha=sha(p.read_bytes()))for p in folder.iterdir()if p.is_file()}
    for path,s in sources():assert (folder/path).read_text()==s
    files=sorted(folder.glob('*.py'))
    with __import__('tempfile').TemporaryDirectory() as tmp:
        for c,name in names.items():
            p=Path(tmp)/('held_'+c+'.py')
            p.write_text((base/'held'/p.name).read_text().replace('from '+c+' import','from '+name+' import'))
            files.append(p)
        r=stage(files,dict(product=[p.stem for p in files if p.name.startswith('test_')],independent=['held_'+c for c in names]))
        assert passed(r),r
        return r

def outcomes(rows):
    return {k:{g:[v['n'],len(v['failures']),len(v['errors']),v['skips']]for g,v in r['groups'].items()}for k,r in rows.items()}
def same(k,v):assert json.loads(json.dumps(v))==read(k),k
if __name__=='__main__':
    for f in ['held.sha','protocol.sha']:
        for line in (base/f).read_text().splitlines():
            digest,p=line.split()
            assert sha((base/p).read_bytes())==digest
    same('results',analysis())
    same('replay',run())
    same('forecast',experiment())
    print(product(),flush=True)
    assert outcomes(all_tests())==outcomes(read('grades'))
    print('Reproduced receipts, 24 grades, resource ceilings, planner, enumerations and transfer.')
