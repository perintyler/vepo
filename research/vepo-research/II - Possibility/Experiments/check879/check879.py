from transfer870 import *
from compact878 import data,verify
from route_audit import audit
from repair_rules import labels
E=Path(__file__).parent

def main(folder):
    ix=json.loads(checked('earlier836/sources.json','cc936a6f5aaac067b1d8fddbdfb722d389d0afc0796aee9cf2c01869256af800'))
    history=checked('history118/history.txt','b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1').splitlines()
    packed={r['key']:r for r in map(json.loads,(E.parent/'compact878/main.log').read_text().splitlines())}
    with reader() as binary:
        for row,route,K,mid,z in data():
            key=row['key']
            if 'error' not in row:continue
            assert row['refs']==[history[key],history[row['end']]]
            sources=[fetch(folder,p,ix) for p in row['refs']]
            p=SourceSpace(*sources,binary)
            inv=Grounded(p,binary)
            code,V,B,F,D,L,_=instance(p,inv)
            assert row['code']==code and sorted(V)==row['V']
            assert json.loads(json.dumps([B,F,D,L]))==[row[t] for t in ['B','F','D','K']]
            w=Budget()
            images=[observe(p.a.atlas.paths,s,w) for s in sources]
            xs=[donor(p,image,w) for image in images]
            assert row['inputs']==[sorted(i for i in x if x[i]) for x in xs]
            s=packed[key]
            cap=route.cap
            steps,split=s['steps'],s['split']
            assert max(map(len,steps))==cap
            assert sorted(labels(mid,{i:q for i,(_,q,_) in enumerate(K)}))==z['active']
            assert z['rank']==z['volume']//2
            for a,b,leg in [(route.start,mid,steps[:split]),(mid,route.end,steps[split:])]:
                verify(a,b,F,leg,cap,w)
                assert len(leg)==(sum(a[i]!=b[i] for i in a)+cap-1)//cap
            result=audit(p,inv,images,route,mid,steps,split,D)
            actual=result['work']
            forecast=s['new']
            assert actual['logical']==forecast['raw'] and actual['visits']==forecast['files']
            assert actual['source_bytes']<=actual['materialized']==forecast['once']
            assert result['versions']<=forecast['layouts']
            print(json.dumps(dict(key=key,work=w,mapping=code,discovery=p.discovery,grounding=inv.discovery,
                                  parsing=inv.parsing,audit=result),sort_keys=True),flush=True)
            del p,inv
if __name__=='__main__':main(Path(sys.argv[1]))
