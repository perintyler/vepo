from route_components import endpoints
from route_image import SymbolicRoute
from route_branch import BranchSpectrum
from route_address import select
from route_packets import compact
from effect_spectrum import Budget
from repair_rules import labels
from source_route import run
from earlier836 import fetch,reader,Grounded,SourceSpace,Path,sys,json,gc
E=Path(sys.argv[1])
def rows(name):
    return {r['key']:r for r in map(json.loads,(E.parent/name/'main.log').read_text().splitlines())}

def panel():
    selected=rows('branch877')
    compacted=rows('compact878')
    for key,z in rows('transfer870').items():
        gc.collect()
        w=Budget()
        chunks=[(p,tuple(q),n) for p,q,n in z['K']]
        obs={i:q for i,(_,q,_) in enumerate(chunks)}
        patterns=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
        hard=set(map(tuple,z['F']))
        a,c,cap=endpoints(set(z['V']),hard,obs,*patterns,w)
        d=sum(a[i]!=c[i] for i in a)
        route=SymbolicRoute(a,c,hard,cap,w)
        r=dict(key=key,work=w)
        mid=select(a,c,route.rows,chunks,d//2,(d+1)//2,None,r,BranchSpectrum)
        for t in ('rank','volume','active','lo','hi','target'):assert selected[key][t]==r[t]
        steps,split=route.expand(mid,w)
        path,j,r['packing']=compact(route,mid,steps,split,w)
        assert path==compacted[key]['steps'] and j==compacted[key]['split']
        assert r['packing']['attained']
        print(json.dumps(dict(r,steps=path,split=j),sort_keys=True),flush=True)

def source(folder):
    z=rows('transfer870')[143]
    ix=json.loads((E.parent/'earlier836/sources.json').read_text())
    src=[fetch(folder,k,ix) for k in z['refs']]
    with reader() as binary:
        p=SourceSpace(*src,binary)
        r=run(p,Grounded(p,binary),strategy='symbolic')
    assert r['mapping']==z['code']
    assert r['audit']==rows('check879')[143]['audit']
    assert r['steps']==rows('compact878')[143]['steps']
    print(json.dumps(r,sort_keys=True))
if len(sys.argv)==2:panel()
else:source(Path(sys.argv[2]))
