from policies import *
from rounds import step
def replay(c):
    m=load(base/(c+'.json'))
    observations=load(base/(c+'.probes.json'))['probes']
    binding=dict(common=m['common'],receipts=m['meta'],implementation=sys.implementation.name,
                 version=list(sys.version_info[:2]),runner=runner,invocation=['-I','-B'])
    context=digest(json.dumps(binding,sort_keys=True).encode())
    edges={str(i):r['vs']for i,r in enumerate(m['pairs']) if r['status']=='hit'}
    args=dict(context=context,revision=(root/'maintenance.id').read_text().strip(),incidents=edges)
    traces={}
    for strategy in ['degree','exact']:
        records=[]
        while True:
            result=step(**args,records=records,strategy=strategy)
            v=result['next_probe']
            if v is None:break
            records.append(dict(probe=v,result=observations[v]['status'],binding=result['binding']))
        original=load(base/(c+'.full.json'))['uniform'if strategy=='exact'else 'degree']
        assert [r['probe']for r in records]==[r[0]for r in original['trace']]
        assert sorted([edges[i]for i in result['unresolved']])==sorted(original['unresolved'])
        traces[strategy]=dict(records=records,report=result)
        try:step(**dict(args,revision=(root/'ledger.id').read_text().strip()),records=records)
        except ValueError:pass
        else:raise AssertionError('transferred evidence across revisions')
    return dict(inputs=args,policies=traces)
if __name__=='__main__':
    for c in modules:
        results=replay(c)
        write(base/(c+'.workflow.json'),results)
        print(c,len(results['policies']['degree']['records']))
