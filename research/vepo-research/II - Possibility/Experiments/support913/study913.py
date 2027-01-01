from buffer881 import gc,json,Path,Budget,sys,sources,reader,SourceSpace,Grounded,instance
from logic913 import *
E=Path(__file__).parent

def verify(problem,inv,z):
    code,V,B,F,D,K,_=instance(problem,inv)
    assert code==z['code'] and sorted(V)==z['V'] and json.loads(json.dumps([B,F,D,K]))==[z[t] for t in ['B','F','D','K']]
    paths=[p for p,q,n in K]
    flags=[q for p,q,n in K]
    masks=[{j for j,q in enumerate(flags) if all(t==TRUE or ((abs(t) in active)==(t>0)) for t in q)} for active in map(set,z['inputs'])]
    w=Budget()
    w.charge('live',128)
    dec,edges,req=graph(paths,inv.observations,inv.files)
    assert set(inv.laws)<=set(req)
    back=Paths(dec,edges,w)
    counter=Entails(F,flags,w)
    c=Counter(requests=len(req),direct=len(inv.direct),laws=len(inv.laws),edges=len(edges),facts=len(dec))
    for j,heads in inv.direct:
        assert heads and all(j not in m or (set(heads)&m) for m in masks)
        assert counter.check(j,[(i,) for i in heads]),j
    allids=set(range(len(paths)))
    hist=Counter()
    for key in req:
        j,p,name,sig=key
        uncovered=any(j in m and not back.origins(p,name,sig,m) for m in masks)
        available=back.origins(p,name,sig,allids)
        if key not in inv.laws:
            c['unobserved' if not available else 'donor_gap']+=1
            assert uncovered or not available
            continue
        proofs=inv.laws[key]
        assert proofs and not uncovered
        c['proof_count_max']=max(c['proof_count_max'],len(proofs))
        c['multi_proof']+=int(len(proofs)>1)
        c['multi_origin_union']+=int(len(available)>1)
        for ids in proofs:
            w.charge('proofs',1,200000)
            assert ids and set(ids)<=allids
            origins=back.origins(p,name,sig,set(ids))
            assert origins
            hist[min(origins.values())]+=1
        assert counter.check(j,proofs),key
    w.charge('live',128)
    return dict(key=z['key'],work=w,summary=c,hops=hist,discovery=problem.discovery,grounding=inv.discovery,parsing=inv.parsing)

def main(folders):
    print(json.dumps(controls(),sort_keys=True),flush=True)
    refs={r['key']:r for r in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines())}
    with reader() as binary:
        for key,end,ids,src in sources(folders):
            gc.collect()
            assert ids==refs[key]['refs']
            p=SourceSpace(*src,binary)
            inv=Grounded(p,binary)
            print(json.dumps(verify(p,inv,refs[key]),sort_keys=True),flush=True)
            del p,inv
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
