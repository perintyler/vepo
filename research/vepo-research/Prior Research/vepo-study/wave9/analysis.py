from grade import *
from collections import Counter,defaultdict
reject='A05 A08 B03 B23 C21 C22 D00 D01 D13'.split()
def analysis():
    keys=read('keys');grades=read('grades');usage=read('usage')
    receipts=read('receipts')
    inc=defaultdict(Counter);totals={};invalid=set()
    for batch,row,*series in zip(read('batch'),read('reports'),*[read(k)for k in ('count0','countchecked','countunion')],strict=True):
        tag=batch['tag']
        files={p:b for a in groups.get(tag,tag) for p,b in submitted(a).items()}
        assert receipts[tag]['files']=={p:dict(size=len(b),sha=sha(b))for p,b in files.items()}
        r,=row['report']['results']
        assert [receipts[tag]['pin']]==batch['deltas']==[r['delta_id']]
        assert [x['path'] for x in r['files']]==batch['paths']
        for x in r['files']:
            if x['issue'] is not None:invalid.add(x['path'])
        for s in series:
            assert s['sha']==sha(json.dumps(row['report'],sort_keys=True).encode())
            assert s['n']==len(s['calls']) and set(map(tuple,s['calls']))==set(map(tuple,series[0]['calls']))
            assert all(s[k]==v for k,v in batch.items())
        totals[tag]=[s['n'] for s in series]
        for obj,kind,size in series[0]['calls']:inc[obj][tag]+=1
    assert set(totals)==set(authors)|set(groups)
    sizes={};passing=[]
    for label,(a,c) in keys.items():
        paths=[p for p in submitted(a) if p.endswith(c+'.py')]
        assert len(paths)==2
        for p in paths:assert submitted(a)[p]==(base/'review'/label/Path(p).name).read_bytes()
        sizes[label]=sum(len(submitted(a)[p])for p in paths)
        if sizes[label]<=9000 and not invalid.intersection(paths) and passed(grades[label]):passing.append(label)
    accepted=sorted(set(passing)-set(reject))
    win={c:min((sizes[k],k)for k in accepted if k[0]==c)[1] for c in 'ABCD'}
    rows={}
    for g,people in groups.items():
        ids=[k for k,(a,c) in keys.items()if a in people]
        tokens=sum(usage['v9'+a]['usage']['total_tokens']for a in people)
        net=tokens-sum(usage['v9'+a]['usage']['cached_input_tokens']for a in people)
        size=sum(sizes[k]for k in ids)
        score=lambda valid:''.join(sorted({k[0]for k in ids if k in valid}))
        coverage=score(accepted)
        costs=[sum(totals[t][j] for t in [*people,g]) for j in range(3)]
        rows[g]=dict(attempts=''.join(sorted(k[0]for k in ids)),coverage=coverage,tests_only=score(passing),net=net,total=tokens,size=size,reads=costs,
          caps=[len(coverage)if net<=limit and tokens<=300000 and size<=36000 else 0 for limit in (12000,16000,24000,32000)]+[len(coverage)])
    return dict(winners=win,accepted=accepted,incidence=inc,rows=rows)
if __name__=='__main__':
    a=analysis();save('results',a);del a['incidence'];print(a)
