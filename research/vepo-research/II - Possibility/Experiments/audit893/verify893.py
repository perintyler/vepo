from buffer881 import *
from strict886 import prepare
from route_audit import audit
from compact878 import verify
from repair_rules import labels,toggle,valid
E=Path(__file__).parent
def main(folders):
    saved={r['key']:r for r in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines())}
    answers={r['key']:r for r in map(json.loads,(E.parent/'suffix892/main.log').read_text().splitlines())}
    with reader() as binary:
        for key,end,refs,src in sources(folders):
            if key!=16:continue
            row=saved[key]
            report=answers[key]
            assert refs==row['refs'] and report['stage']=='done'
            assert len({tuple(s['active']) for s in report['queries']})==3
            assert len({tuple(s['selected']) for s in report['queries']})==3
            mids=[]
            for j,query in enumerate(report['queries']):
                gc.collect()
                Budget().charge('live',1)
                z=report|query
                route,K=prepare(row,Budget())
                mid={i:i in z['selected'] for i in route.start}
                assert valid(mid,route.rows)
                assert sorted(route.cuts)==list(map(tuple,z['cuts']))
                p=SourceSpace(*src,binary)
                inv=Grounded(p,binary)
                code,V,B,F,D,L,_=instance(p,inv)
                assert row['code']==code and sorted(V)==row['V']
                assert json.loads(json.dumps([B,F,D,L]))==[row[t] for t in ['B','F','D','K']]
                w=Budget()
                images=[observe(p.a.atlas.paths,s,w) for s in src]
                xs=[donor(p,image,w) for image in images]
                assert row['inputs']==[sorted(i for i in x if x[i]) for x in xs]
                s=z
                cap=route.cap
                steps,split=s['steps'],s['split']
                assert max(map(len,steps))==cap
                assert sorted(labels(mid,{i:q for i,(_,q,_) in enumerate(K)}))==z['active']
                assert z['rank']==[z['volume']//2,0,z['volume']-1][j]
                for a,b,leg in [(route.start,mid,steps[:split]),(mid,route.end,steps[split:])]:
                    verify(a,b,F,leg,cap,w)
                    assert len(leg)==(sum(a[i]!=b[i] for i in a)+cap-1)//cap
                obs={j:q for j,(_,q,_) in enumerate(K)}
                step0=toggle(route.start,steps[0])
                swapped=toggle(route.start,steps[1])
                shadow=toggle(step0,steps[1])
                assert labels(step0,obs)!=labels(shadow,obs)
                from attached_inverse import lift
                def project(x):
                    a=p.a
                    full=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
                    return observe(a.atlas.paths,a.atlas.materialize(full),w)
                assert project(step0)!=project(shadow)
                actual_mid=project(mid)
                diffs=[sum(actual_mid.get(k)!=other.get(k) for k in actual_mid.keys()|other.keys()) for other in mids]
                assert all(diffs)
                mids.append(actual_mid)
                contrast=labels(step0,obs)!=labels(swapped,obs)
                assert sum(route.start[i]!=mid[i] for i in route.start)==z['target']
                result=audit(p,inv,images,route,mid,steps,split,D)
                actual=result['work']
                forecast=s['forecast']
                assert actual['logical']==forecast['raw'] and actual['visits']==forecast['files']
                assert actual['source_bytes']<=actual['materialized']==forecast['once']
                assert result['versions']<=forecast['layouts']
                print(json.dumps(dict(key=key,query=j,diffs=diffs,contrast=contrast,work=w,mapping=code,discovery=p.discovery,grounding=inv.discovery,
                                      parsing=inv.parsing,audit=result),sort_keys=True),flush=True)
                del p,inv
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
