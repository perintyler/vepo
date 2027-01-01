from integrate import *
from collections import Counter,defaultdict
def metrics():
    grades=read('grades')
    exclusions=read('exclusions')
    usage=read('usage')
    receipts=read('receipts')
    versions=['count0','countchecked','countunion']
    calls={b:{r['tag']:r for r in read(b)}for b in versions}
    for k,rec in receipts.items():
        for p,r in rec['files'].items():
            raw=next((base/'submissions'/a/p).read_bytes() for a in (members(k) if k in teams else [k])if (base/'submissions'/a/p).exists())
            assert hashlib.sha256(raw).hexdigest()==r['sha'] and not r['mode']
    issues=defaultdict(list)
    graph={}
    for spec,report in zip(read('batch'),read('reports'),strict=True):
        key=spec['tag']
        result=report['report']['results'][0]
        assert spec['deltas']==[result['delta_id']]
        assert spec['paths']==[v['path']for v in result['files']]
        assert receipts[key.removeprefix("control-")]["pin"]==result["delta_id"]
        issues[key]=[v["path"]for v in result["files"]if v["issue"]]
        for b,records in calls.items():
            z=records[key]
            assert all(z[k]==v for k,v in spec.items())
            assert z['sha']==hashlib.sha256(json.dumps(report['report'],sort_keys=True).encode()).hexdigest()
            assert len(z['calls'])==z['n']
            assert set(map(tuple,z['calls']))==set(map(tuple,calls['count0'][key]['calls']))
    out={}
    for team in teams:
        ks=members(team)
        rows=[usage[k]for k in ks]
        assert all(r['db_total']==r['usage']['total_tokens'] and r['model']in ('gpt-6.2-sol','gpt-6-luna') for r in rows)
        c=Counter()
        for r in rows:c.update(r['usage'])
        total=c['total_tokens']
        net=total-c['cached_input_tokens']
        points={}
        source=0
        for l in 'ABCD':
            fs=files(l)
            cost=sum(receipts[team]['files'].get(f,{}).get('bytes',0)for f in fs)
            source+=cost
            bound=all(f in receipts[team]['files'] and path(f) not in issues[team]+issues[who(team,l)]for f in fs)
            tests=[grades[team][0][kind+l] for kind in ('test_','held_')]
            points[l]=int(bound and cost<=12000 and all(v['n']>0 and not v['bad'] for v in tests) and l not in exclusions.get(team,[]))
        score=sum(points.values())
        def admit(cap,raw):
            return score if (cap is None or net<=cap)and(not raw or total<=300000)and source<=61440 else 0
        accepted=admit(24000,True)
        budgets={str(cap):[admit(cap,x)for x in (True,False)]for cap in (8000,12000,16000,24000,32000,None)}
        operations={}
        for b in versions:
            v=calls[b]
            lookups=sum(v[k]['n']for k in ks+[team])
            control=sum(v['control-'+k]['n']for k in ks)
            edges=defaultdict(Counter)
            for k in ks+[team]:
                for oid,kind,size in v[k]['calls']:edges[oid][k]+=1
            graph[team+'-'+b]=edges
            operations[b]=dict(total=lookups,one_file_controls=control,
               combined_points=accepted if lookups<=150 else 0,
               bytes=sum(z[2]for k in ks+[team]for z in v[k]['calls']))
        out[team]=dict(members=ks,score=score,points=points,accepted=accepted,usage=c,
            net=net,budgets=budgets,bytes=source,verification=operations)
    winners=[min([t for t in teams if t.startswith(m)],key=lambda t:(-out[t]['accepted'],out[t]['usage']['total_tokens'],t))for m in ('sol','luna')]
    selected=min(winners,key=lambda t:(-out[t]['accepted'],out[t]['bytes'],t))
    return dict(teams=out,winners=winners,selected=selected),graph
if __name__=='__main__':
    result,graph=metrics()
    save('results',result)
    save('incidence',graph)
    for k,t in result['teams'].items():print(k,t['points'],t['accepted'],t['usage']['total_tokens'],t['net'],[v['total']for v in t['verification'].values()])
    print(result['selected'])
