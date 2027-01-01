from check import *
from collections import Counter,defaultdict
import difflib
def changed(k):
    delta=[]
    for f in paths(names[k][1]):
        p=base/'code'/k/f
        if not p.exists():continue
        old=base/'base'/f
        a=old.read_text().splitlines(True) if old.exists()else []
        b=p.read_text().splitlines(True)
        delta.extend(s[1:]for s in list(difflib.unified_diff(a,b,n=0))[2:]if s.startswith(('+','-')))
    return len(delta),len(''.join(delta).encode())
def metrics():
    grades=read('grades')
    exclusions=read('exclusions')
    usage=read('usage')
    receipts=read('receipts')
    versions=['count0','countchecked','countunion']
    calls={b:{r['tag']:r for r in read(b)}for b in versions}
    for k,rec in receipts.items():
        for p,r in rec['files'].items():
            raw=next((base/'code'/a/p).read_bytes() for a in (members(k) if k in teams else [k])if (base/'code'/a/p).exists())
            assert hashlib.sha256(raw).hexdigest()==r['sha'] and r['mode']==(p=='replay_trace.py')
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
        changes=[changed(k)for k in ks]
        source=sum(v for _,v in changes)
        a=grades[team][0];old=grades[team+'-legacy'][0]
        points={}
        for l in files:
            bound=all(p in receipts[team]['files'] and 'scripts/'+p not in issues[team]+issues[who(team,l)]for p in paths(l))
            passes=all(ok(a[v+l])for v in ['held','new','base'])
            assert not ok(grades['base'][0]['held'+l])
            points[l]=int(bound and passes and not ok(old['new'+l])and l not in exclusions.get(team,[]))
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
            net=net,budgets=budgets,bytes=source,lines=sum(l for l,_ in changes),verification=operations)
    mix={}
    for model in ('sol','luna'):
        deviations=[]
        for x in range(16):
            r=grades[model+'-mix-'+str(x)][0]
            for i,l in enumerate(files):
                right=grades[model+('4' if (x>>i)&1 else '1')][0]
                for group in ['held','new']:
                    if ok(r[group+l])!=ok(right[group+l]):deviations.append([x,l,group])
        mix[model]=dict(deviations=deviations,cross=sum(ok(grades[model+'-mix-'+str(x)][0]['cross'])for x in range(16)))
    return dict(teams=out,mix=mix,cpu=sum(r[1]['cpu']for r in grades.values()),maxrss=max(r[1]['maxrss']for r in grades.values())),graph
if __name__=='__main__':
    result,graph=metrics()
    save('results.json',result)
    save('incidence.json',graph)
    for k,t in result['teams'].items():print(k,t['points'],t['accepted'],t['usage']['total_tokens'],t['net'],[v['total']for v in t['verification'].values()])
    print(result['mix'])
