from buffer881 import gc,json,Path,sys,sources,reader,SourceSpace,Grounded,instance
from logic914 import *
from call_paths import covered,clauses
from route_components import endpoints
from repair_rules import toggle
E=Path(__file__).parent

def filter_laws(laws,masks):
    return {key:[ids for ids in terms if any(key[0] in m and set(ids)<=m for m in masks)]
            for key,terms in laws.items()}

def test():
    sig=('name',)
    direct=(0,'a','X',sig)
    other=(0,'b','Y',sig)
    full={direct:[[1]],other:[[1,2]]}
    assert filter_laws(full,[{0,1,2}])==full
    assert filter_laws(full,[{0,1},{1,2}])=={direct:[[1]],other:[]}
    back=Paths([(1,'a','X',sig)],[(2,'b','Y','a','X')],Budget())
    assert back.origins(*direct[1:],{0,1}) and not back.origins(*other[1:],{0,1})
    assert back.origins(*other[1:],{0,1,2})
    parts=[('a',i,TRUE,i+1,1,0) for i in range(3)]
    assert clauses(parts,{other:[]},Budget())=={(-1,)}

def verify(problem,inv,z,prior):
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
    filtered=filter_laws(inv.laws,masks)
    c=Counter(laws=len(filtered))
    new={k:v for k,v in filtered.items() if v!=inv.laws[k]}
    c['filtered']=len(new)
    c['empty']=sum(not v for v in new.values())
    c['removed']=sum(len(inv.laws[k])-len(v) for k,v in new.items())
    rows=sorted(clauses(problem.chunks,new,w)-set(F))
    assert all(valid(x,rows) for x in seeds)
    c['new']=len(rows)
    w.charge('live',128)
    M=Models(V,F,seeds,w)
    def failed(active,direct=False):
        bad=set()
        for key,proofs in new.items():
            j,p,name,sig=key
            if j not in active:continue
            w.charge('supports',1+sum(map(len,proofs)))
            yes=any(set(t)<=active for t in proofs)
            if direct:
                by_path=any(back.origins(p,name,sig,m&active) for m in masks if j in m)
                assert yes==by_path
            if not yes:bad.add(key)
        return bad
    counters=[]
    for row in rows:
        x=M.find({-t for t in row})
        if x is None:continue
        bad=failed(labels(x,flags),True)
        assert bad
        w.charge('answers',len(x)+len(bad),2000000)
        counters.append([row,sorted(i for i in V if x[i]),sorted(bad)])
    c['violable']=len(counters)
    a,b,_=endpoints(V,set(F),flags,*masks,w)
    paths={}
    for tag in ['old','size']:
        sample,=prior[tag]['samples']
        x=a
        visits=[]
        for step in range(len(sample['steps'])+1):
            w.charge('layout',len(flags))
            active=labels(x,flags)
            bad=failed(active,True)
            assert bool(bad)==(not valid(x,rows)) and valid(x,F)
            visits.append(len(bad))
            if step==sample['split']:assert sorted(active)==sample['active']
            if step<len(sample['steps']):x=toggle(x,sample['steps'][step])
        assert x==b
        paths[tag]=dict(visits=visits,middle=visits[sample['split']])
    w.charge('live',128)
    return dict(key=z['key'],work=w,summary=c,new=rows,counters=counters,paths=paths,
                changes=sorted(new.items()),grounding=inv.discovery)

def main(folders):
    test()
    def saved(f):return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}
    refs=saved('buffer881/data.log')
    solutions=saved('choose898/main.log')
    with reader() as binary:
        for key,end,ids,src in sources(folders):
            gc.collect()
            assert ids==refs[key]['refs']
            p=SourceSpace(*src,binary)
            inv=Grounded(p,binary)
            print(json.dumps(verify(p,inv,refs[key],solutions[key]),sort_keys=True),flush=True)
            del p,inv
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
