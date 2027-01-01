from analysis import *
directory=common/'memory'
def fetch(n):return read(directory/(n+'.json'))
def proposal(k):return (directory/'submissions'/k/'test_extra_R.py').read_bytes()
def pin_all():
    assignment=list('abcd')
    random.Random(543297).shuffle(assignment)
    blind={}
    receipts={}
    folder=directory/'review';folder.mkdir(exist_ok=True)
    for i,k in enumerate(assignment):
        suite=proposal(k)
        name='case'+str(i)
        (folder/(name+'.py')).write_bytes(suite)
        blind[name]=k
        f='scripts/test_extra_R.py'
        info=pinfiles('memory-'+k,{f:suite})
        report=json.loads(cli('syntax','--delta',info['pin'],'--json',source('R'),f))
        receipts[k]=dict(**info,syntax=report)
    save(directory/'ids.json',blind)
    save(directory/'pins.json',receipts)
def replay():
    out={}
    core={f.name:f.read_bytes()for f in (common/'base').glob('*.py')}
    for k in 'abcd':
        raw=proposal(k)
        files={**core,'test_extra_R.py':raw}
        def one(inputs):return attempt(inputs,{'new':['test_extra_R']})
        out[k]={'reference':one(files)}
        if sys.version_info.minor==13:
            for n,title,p,code,test,witness in variants():
                if n.startswith('R'):out[k][n]=one({**files,p:code})
    return out
def calculate():
    u=load('usage')
    results={}
    for label,k in fetch('ids').items():
        pin=fetch('pins')[k]
        assert (directory/'review'/(label+'.py')).read_bytes()==proposal(k)
        row,=pin['syntax']['results']
        assert row['delta_id']==pin['pin'] and row['status']=='clean'
        assert pin['files']['scripts/test_extra_R.py']['sha']==sha(proposal(k))
        raw=u['v8m'+k]['usage']['total_tokens']
        net=raw-u['v8m'+k]['usage']['cached_input_tokens']
        admissible=raw<=100000 and net<=9000 and len(proposal(k))<=3400
        valid=label not in fetch('exclude')and all(good(fetch('checks'+v)[k]['reference']['groups']['new'])for v in ('11','13','14'))
        detected=[n for n,t in fetch('checks13')[k].items() if n.startswith('R')and not good(t['groups']['new'])]
        results[k]=dict(note=fetch('key')[k],valid=valid,admitted=admissible,raw=raw,net=net,size=len(proposal(k)),credit=detected if valid and admissible else [])
    return results
if __name__=='__main__':
    if sys.argv[1]=='pin':pin_all()
    elif sys.argv[1]=='check':save(directory/('checks'+str(sys.version_info.minor)+'.json'),replay())
    else:
        out=calculate();save(directory/'results.json',out);print(out)
