from buffer881 import gc,json,Path,sys,sources,reader,SourceSpace,Grounded,instance
from logic913 import Budget,Paths,graph,Counter
from study915 import filter_laws
from call_paths import clauses
from route_components import endpoints
from route_saturation import minimum_total_bound,SaturatedRoute
from route_audit import audit
from repair_rules import valid,labels
from source_optimum import assemble
from rust_observations import parse
from attached_ordinal import fingerprint
from attached_inverse import observe
from verify900 import decode
E=Path(__file__).parent

class Reader(Grounded):
    def _verify(self,binary,image,x,read):
        result=super()._verify(binary,image,x,read)
        if not getattr(self,'tracking',False):return result
        # The original method checked full-file records by multiplicity and offsets.
        w=self.measure
        w.charge('live',128)
        if read is parse:
            w.charge('independent_middle',1)
            return result
        w.charge('boundaries',1)
        assert valid(x,self.rows)
        m=labels(x,self.obs)
        here=[m&d for d in self.donors]
        for j,p,name,sig in self.laws:
            w.charge('queries',1)
            if j not in m:continue
            count=sum(bool(self.back.origins(p,name,sig,h)) for h in here if j in h)
            assert count in (1,2)
            w['shared' if count==2 else 'single']+=1
        return result

def check(p,inv,src,z,r,fix):
    code,V,B,F,D,K,_=instance(p,inv)
    assert code==z['code'] and sorted(V)==z['V'] and json.loads(json.dumps([B,F,D,K]))==[z[t] for t in ['B','F','D','K']]
    w=Budget()
    obs=inv.obs={i:q for i,(_,q,_) in enumerate(K)}
    images=[observe(p.a.atlas.paths,s,w) for s in src]
    old,new=[decode(p,im)[0] for im in images]
    inv.donors=ds=[set(old),set(new)]
    assert ds==[labels({i:i in active for i in V},obs) for active in z['inputs']]
    filtered=filter_laws(inv.laws,ds)
    extra=set(clauses(p.chunks,filtered,w))-set(F)
    assert extra==set(map(tuple,fix['new']))
    hard=inv.rows=set(F)|extra
    a,b,cap=endpoints(V,hard,obs,*ds,w)
    assert sorted(i for i in a if a[i])==r['start'] and sorted(i for i in b if b[i])==r['end']
    cap=minimum_total_bound(a,b,hard,cap,w)
    assert cap==r['peak']
    route=SaturatedRoute(a,b,hard,cap,w)
    assert sorted(route.cuts)==list(map(tuple,r['cuts']))
    dec,edges,req=graph([p for p,q,n in K],inv.observations,inv.files)
    for tag in ['size','old']:
        gc.collect()
        s=r[tag]
        mid={i:i in s['selected'] for i in V}
        active=labels(mid,obs)
        assert valid(mid,route.rows) and sorted(active)==s['active']
        assert sum(a[i]!=mid[i] for i in a)==s['target']
        files=assemble(p,s['active'],Budget())
        recovered,reading=decode(p,files)
        assert set(recovered)==active
        assert all(old[j]==recovered[j] for j in old.keys()&active)
        price=dict(size=sum(map(len,files.values())),old=sum(len((old if j in old else recovered)[j]) for j in active^ds[0]))
        assert price[tag]==s['value']
        inv.measure=Budget()
        inv.back=Paths(dec,edges,inv.measure)
        inv.tracking=True
        report=audit(p,inv,images,route,mid,s['steps'],s['split'],D)
        inv.tracking=False
        assert report['boundaries']==inv.measure['boundaries'] and inv.measure['independent_middle']==1
        assert report['middle']['image']==fingerprint(files)
        print(json.dumps(dict(key=r['key'],tag=tag,prices=price,proof=inv.measure,reading=reading,
              mapping=code,work=w,audit=report,discovery=p.discovery,grounding=inv.discovery,parsing=inv.parsing),sort_keys=True),flush=True)
def main(folders):
    def saved(f):return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}
    refs=saved('buffer881/data.log')
    fixes=saved('cooccur915/main.log')
    solutions=saved('routes920/main.log')
    with reader() as binary:
        for key,end,ids,src in sources(folders):
            gc.collect()
            assert ids==refs[key]['refs']
            p=SourceSpace(*src,binary)
            inv=Reader(p,binary)
            check(p,inv,src,refs[key],solutions[key],fixes[key])
            del inv,p
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
