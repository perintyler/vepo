from effect_spectrum import Budget
from repair_rules import labels, valid
from route_components import endpoints
from route_packets import compact
from route_saturation import SaturatedRoute, minimum_total_bound
from route_suffix import SuffixIndex
from route_address import realize
from buffer881 import sources,reader,SourceSpace,Grounded,Path,sys,json,gc
from source_route import run
E=Path(sys.argv[1])
def rows(name):
    return {r['key']:r for r in map(json.loads,(E.parent/name/'main.log').read_text().splitlines())}
def panel(z,key):
    known=rows('strict886')[key] if key!=16 else rows('suffix892')[key]
    w=Budget()
    chunks=[(p,tuple(q),n) for p,q,n in z['K']]
    obs={i:q for i,(_,q,_) in enumerate(chunks)}
    patterns=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
    hard=set(map(tuple,z['F']))
    a,c,cap=endpoints(set(z['V']),hard,obs,*patterns,w)
    d=sum(a[i]!=c[i] for i in a)
    cap=minimum_total_bound(a,c,hard,cap,w)
    route=SaturatedRoute(a,c,hard,cap,w)
    r=dict(key=key,work=w,peak=cap,distance=d,queries=[])
    lo,hi=d//2,(d+1)//2
    index=SuffixIndex(a,c,route.rows,chunks,lo,hi,r)
    for t in ('volume','peak','distance'):assert known[t]==r[t]
    assert sorted(route.cuts)==list(map(tuple,known['cuts']))
    for j,rank in enumerate([index.n//2,0,index.n-1]):
        s={}
        active=index.walk(rank,s)
        back=s['inverse']={}
        index.walk(None,back,active)
        assert back['rank']==rank
        mid=realize(a,c,route.rows,chunks,lo,hi,index.order,index.rep,active,s['lo'],s['hi'],s)
        steps,split=route.expand(mid,w)
        path,k,s['packing']=compact(route,mid,steps,split,w)
        assert max(map(len,path))==cap
        s.update(steps=path,split=k,selected=sorted(i for i in mid if mid[i]))
        if key in [16,48]:
            prior=rows('suffix892')[key]['queries'][j]
            for t in ('lo','hi','rank','active','steps','target','selected','split'):assert s[t]==prior[t],t
        r['queries'].append(s)
    print(json.dumps(r,sort_keys=True),flush=True)
def source(folders):
    key=16
    with reader() as binary:
        for i,end,refs,src in sources(folders):
            if i!=key:continue
            p=SourceSpace(*src,binary)
            r=run(p,Grounded(p,binary),strategy='saturate')
            expected=rows('suffix892')[key]['queries'][0]
            for t in ('lo','hi','rank','active','steps','target','selected','split'):assert r[t]==expected[t],t
            assert r['audit']==json.loads((E.parent/'audit893/main.log').read_text().splitlines()[0])['audit']
            print(json.dumps(r,sort_keys=True))
            return
    raise ValueError('missing input')
if len(sys.argv)>2:source(list(map(Path,sys.argv[2:])))
else:
    for z in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines()):
        gc.collect()
        panel(z,z['key'])
