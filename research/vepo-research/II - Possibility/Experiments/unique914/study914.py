from buffer881 import gc,json,Path,Budget,sys,sources,reader,SourceSpace,Grounded,instance
from logic914 import *
E=Path(__file__).parent

def verify(problem,inv,z):
    code,V,B,F,D,K,_=instance(problem,inv)
    assert code==z['code'] and sorted(V)==z['V'] and json.loads(json.dumps([B,F,D,K]))==[z[t] for t in ['B','F','D','K']]
    paths=[p for p,q,n in K]
    flags={i:q for i,(_,q,_) in enumerate(K)}
    seeds=[{i:i in s for i in V} for s in map(set,z['inputs'])]
    masks=[labels(x,flags) for x in seeds]
    w=Budget()
    w.charge('live',128)
    dec,edges,req=graph(paths,inv.observations,inv.files)
    back=Paths(dec,edges,w)
    index=distinct(dec,edges,w)
    M=Models(V,F,seeds,w)
    c=Counter()
    found=[]
    unresolved=[]
    cache={}
    for key in sorted(inv.laws):
        j,p,name,sig=key
        s=origins(index,p,name,sig)
        for m in masks:assert firing(s,m)==back.origins(p,name,sig,m).keys()
        if len(s)<2:continue
        c['multi']+=1
        if any(j in m and len(firing(s,m))>1 for m in masks):
            c['donor']+=1
            continue
        seen=False
        for x,y in combinations(sorted(s),2):
            for u,v in product(sorted(s[x],key=sorted),sorted(s[y],key=sorted)):
                w.charge('attempts',1,2000000)
                ids=u|v|{j}
                w.charge('candidate',2*len(ids),2000000)
                need=frozenset(i for k in ids for i in flags[k] if i!=TRUE)
                if any(-i in need for i in need):
                    c['opposed']+=1
                    continue
                if need not in cache:
                    w.charge('live',128)
                    witness=M.find(need)
                    cache[need]=witness, M.split
                    if witness:w.charge('materialized',len(V),2000000)
                witness,split=cache[need]
                if witness is None:
                    c['search' if split else 'bcp']+=1
                    continue
                active=labels(witness,flags)
                assert j in active and {x,y}<=back.origins(p,name,sig,active).keys()
                c['actual']+=1
                if not seen:
                    found.append(dict(request=key,pair=[x,y],needs=sorted(need),active=sorted(active),
                                       bits=sorted(i for i in V if witness[i])))
                    seen=True
        c['ambiguous']+=int(seen)
    w.charge('live',128)
    c['queries']=len(cache)
    return dict(key=z['key'],work=w,summary=c,found=found,grounding=inv.discovery)

def main(folders):
    print(json.dumps(test(),sort_keys=True),flush=True)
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
