from teams import *
from collections import Counter,defaultdict
def read(f):
    return json.loads((base/(f+'.json')).read_bytes())
def metrics():
    grades=read('grades')
    usage=read('usage')
    versions=['count0','countchecked','countunion']
    calls={b:{v['tag']:v for v in read(b)}for b in versions}
    graph={}
    for spec,report in zip(read('batch'),read('reports'),strict=True):
        key=spec['tag']
        result=report['report']['results'][0]
        assert spec['deltas']==[result['delta_id']]
        assert spec['paths']==[v['path']for v in result['files']]
        assert all(not f['issue'] and not f['executable']for f in result['files'] if f['path'].endswith('.py'))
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
        assert all(r['db_total']==r['usage']['total_tokens'] and r['model']=='gpt-6.2-sol' for r in rows)
        c=Counter()
        for r in rows:c.update(r['usage'])
        total=c['total_tokens']
        net=total-c['cached_input_tokens']
        source=sum(p.stat().st_size for k in ks for p in (base/'code'/k).glob('*.py'))
        changed=sum(p.stat().st_size for k in ks for p in (base/'scored'/k).glob('*.py'))
        original=source
        source+=(base/'frontier.py').stat().st_size if team.startswith('graph')else 0
        points={l:int(grades[k][0].get(l)==[385,16])for k in ks for l in names[k][-1]}
        assert len(points)==8
        score=sum(points.values())
        def admit(cap,raw):
            return score if (cap is None or net<=cap) and (not raw or total<=260000) and source<=45000 else 0
        accepted=admit(18000,True)
        budgets={str(cap):[admit(cap,x)for x in (True,False)]for cap in (8000,12000,18000,24000,None)}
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
        out[team]=dict(members=ks,usage=c,noncached=net,bytes=source,namespace_growth=changed-original,
            points=points,budgets=budgets,accepted=accepted,verification=operations,
            actions=sum(len(read('actions')[k])for k in ks),
            validation_cpu_seconds=sum(grades[k][1]['user_seconds']+grades[k][1]['system_seconds']for k in ks),
            largest_validator_maxrss_bytes=max(grades[k][1]['maxrss']for k in ks))
    selected=min(out,key=lambda k:(-out[k]['accepted'],out[k]['usage']['total_tokens'],k))
    return dict(teams=out,selected=selected),graph
if __name__=='__main__':
    d,g=metrics()
    save('results.json',d)
    save('incidence.json',g)
    print(d['selected'])
    for k,v in d['teams'].items():print(k,v['accepted'],v['noncached'],v['bytes'],v['namespace_growth'])
