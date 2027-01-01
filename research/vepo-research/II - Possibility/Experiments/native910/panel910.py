from effect_spectrum import Budget
from repair_rules import labels, valid
from route_components import endpoints
from route_packets import compact
from route_saturation import SaturatedRoute, minimum_total_bound
from route_priced import Dual
from route_winners import Table,choose
from attached_ordinal import fingerprint
from verify900 import decode
from base64 import b64decode
from route_address import realize
from buffer881 import sources,reader,SourceSpace,Grounded,Path,sys,json,gc
from source_optimum import run
E=Path(sys.argv[1])
def rows(name):
    return {r['key']:r for r in map(json.loads,(E.parent/name/'main.log').read_text().splitlines())}
def panel(z,key):
    known=rows('choose898')[key]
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
    index=Dual(a,c,route.rows,chunks,lo,hi,r)
    assert sorted(route.cuts)==list(map(tuple,known['cuts']))
    for tag in ['zero','size','old']:
        prices=[0 if tag=='zero' else n for _,_,n in chunks]
        origin=index.donor if tag=='old' else set()
        w=Budget()
        table=Table(index,chunks,prices,origin,w)
        assert list(table.result)==known[tag]['answer']
        rec=r[tag]=dict(work=w,answer=table.result,samples=[])
        for sample in known[tag]['samples']:
            s={}
            active=choose(index,table,sample['rank'],s)
            mid=realize(a,c,route.rows,chunks,lo,hi,index.order,index.rep,active,s['lo'],s['hi'],s)
            steps,split=route.expand(mid,w)
            path,k,s['packing']=compact(route,mid,steps,split,w)
            assert max(map(len,path))==cap
            s.update(steps=path,split=k,selected=sorted(i for i in mid if mid[i]))
            for t in ('lo','hi','rank','active','steps','target','selected','split'):assert s[t]==sample[t],t
            rec['samples'].append(s)
        del table
        gc.collect()
    print(json.dumps(r,sort_keys=True),flush=True)

def source(folders):
    with reader() as binary:
        for key,end,refs,src in sources(folders):
            if key!=16:continue
            p=SourceSpace(*src,binary)
            r=run(p,Grounded(p,binary),'size',emit=True)
            prior=next(x for x in map(json.loads,(E.parent/'audit900/main.log').read_text().splitlines())
                       if x['key']==key and x['tag']=='size')
            assert r['audit']==prior['audit']
            files={p:b64decode(b,validate=True) for p,b in r['files_base64'].items()}
            assert fingerprint(files)==prior['audit']['middle']['image']
            decoded,w=decode(p,files)
            assert sorted(decoded)==r['active']
            assert r['prices']==dict(occurrences=prior['changed'],size=prior['prices']['size'],changed=prior['prices']['old'])
            print(json.dumps(dict(r,revisions=refs),sort_keys=True))
            return
    raise ValueError('missing input')

if len(sys.argv)>2:source(list(map(Path,sys.argv[2:])))
else:
    for z in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines()):
        gc.collect()
        panel(z,z['key'])
