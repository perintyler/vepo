from buffer881 import *
from strict886 import prepare
from route_audit import audit
from compact878 import verify
from repair_rules import labels,valid
from attached_inverse import lift,parse
E=Path(__file__).parent

def decode(p,image):
    w=Budget()
    indices={}
    for name,stream in zip(p.a.atlas.paths,p.a.atlas.streams,strict=True):
        if name not in image:continue
        x=parse(stream,image[name],w)
        for j,(g,data) in enumerate(stream):
            if data and (not g or x[abs(g)]==(g>0)):
                indices[name,j]=data
    assert {k for k,j in indices}==set(image)
    obs={j:indices[k,t] for j,(k,t,*_) in enumerate(p.chunks) if (k,t) in indices}
    assert len(obs)==len(indices)
    assert sum(map(len,obs.values()))==sum(map(len,image.values()))
    return obs,w

def main(folders):
    saved={r['key']:r for r in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines())}
    answers={r['key']:r for r in map(json.loads,(E.parent/'choose898/main.log').read_text().splitlines())}
    with reader() as binary:
        for key,end,refs,src in sources(folders):
            gc.collect()
            row=saved[key]
            z=answers[key]
            assert refs==row['refs']
            route,K=prepare(row,Budget())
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
            obs={i:q for i,(_,q,_) in enumerate(K)}
            old,basework=decode(p,images[0])
            assert set(old)==labels(route.start,obs)
            for tag in ('size','old'):
                gc.collect()
                w=Budget()
                w.charge('live',1)
                s,=z[tag]['samples']
                assert s['rank']==0 and z[tag]['answer'][1]==1
                mid={i:i in s['selected'] for i in V}
                assert valid(mid,route.rows)
                cap=route.cap
                steps,split=s['steps'],s['split']
                assert max(map(len,steps))==cap
                assert sum(map(len,steps))==z['distance']
                assert sum(route.start[i]!=mid[i] for i in V)==s['target'] in [z['distance']//2,(z['distance']+1)//2]
                for a,b,leg in [(route.start,mid,steps[:split]),(mid,route.end,steps[split:])]:
                    verify(a,b,F,leg,cap,w)
                    assert len(leg)==(sum(a[i]!=b[i] for i in a)+cap-1)//cap
                a=p.a
                full=lift(a.atlas,{i:mid[i] for i in a.source},a.archive)
                image=observe(a.atlas.paths,a.atlas.materialize(full),w)
                new,reading=decode(p,image)
                assert sorted(new)==s['active'] and set(new)==labels(mid,obs)
                assert all(new[j]==old[j] for j in new.keys()&old.keys())
                delta=old.keys()^new.keys()
                sizes=dict(size=sum(map(len,new.values())),old=sum(len((old if j in old else new)[j]) for j in delta))
                assert sizes[tag]==z[tag]['answer'][0]
                result=audit(p,inv,images,route,mid,steps,split,D)
                actual=result['work']
                assert result['middle']['size']==sizes['size']
                forecast=s['forecast']
                assert actual['logical']==forecast['raw'] and actual['visits']==forecast['files']
                assert actual['source_bytes']<=actual['materialized']==forecast['once']
                assert result['versions']<=forecast['layouts']
                print(json.dumps(dict(key=key,tag=tag,prices=sizes,changed=len(delta),base=basework,reading=reading,
                                      mapping=code,work=w,discovery=p.discovery,grounding=inv.discovery,
                                      parsing=inv.parsing,audit=result),sort_keys=True),flush=True)
            del p,inv,old,new,images
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
