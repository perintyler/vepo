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

from fracture934 import partitions,encode,System,split
from bridge923 import closure,signed
from repair_rules import toggle
from types import SimpleNamespace

def check(p,inv,src,z,r,fix,newroute):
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
    assert cap==newroute['cap']
    key=r['key']
    s=newroute.get('prior') or newroute['trials'][newroute['success']]
    x,y=[{i:i in ids for i in V} for ids in [s['start'],s['end']]]
    assert [labels(t,obs) for t in [x,y]]==ds
    assert all(valid(t,hard) for t in [x,y])
    assert y==b and x!=a
    steps=s['steps']
    d=sum(map(len,steps))
    assert d==newroute['distance'] and max(map(len,steps))==cap
    assert len(steps)==(d+cap-1)//cap
    assert sum(x[i]!=y[i] for i in V)==d
    cert=Budget()
    pins=[closure(hard|signed(obs,m),V,cert)[2] for m in ds]
    opposed={abs(t) for t in pins[0] if -t in pins[1]}
    assert opposed=={i for i in V if a[i]!=b[i]}
    parts,=partitions(a,b,hard,cap,cert)
    p0=parts[0][0]
    others=parts[1:]
    if key==16:
        assert len(parts[0])+len(parts[1])>cap
        others=parts[1:2]
    clauses0,soft,n=encode(a,b,hard,set(),obs,False,cert)
    sys=System(clauses0,soft,cert)
    costs=[]
    for block in others:
        j=block[0]
        for sign in [1,-1]:
            t=sign*p0 if a[p0] else -sign*p0
            u=-sign*j if a[j] else sign*j
            costs.append(split(sys,t,u)['cost'])
    assert len(opposed)+min(v for v in costs if v is not None)==d
    cur=x
    bad=a
    violations=[]
    split_at=len(steps)//2
    assert all(len(set(h))==len(h)>0 and set(h)<=V for h in steps)
    for k,batch in enumerate(steps,1):
        cur=toggle(cur,batch)
        bad=toggle(bad,batch)
        w.charge('check',len(V)+2*sum(map(len,hard)))
        assert valid(cur,hard)
        if k==split_at:mid=cur
        if not valid(bad,hard):violations.append(k)
    assert cur==y and bad!=b
    neg=dict(failed=violations,mask=labels(bad,obs)==ds[1])
    dec,edges,req=graph([path for path,q,n in K],inv.observations,inv.files)
    inv.measure=Budget()
    inv.back=Paths(dec,edges,inv.measure)
    inv.tracking=True
    report=audit(p,inv,images,SimpleNamespace(start=x,end=y),mid,steps,split_at,D)
    inv.tracking=False
    assert report['boundaries']==inv.measure['boundaries']==len(steps)+1
    assert inv.measure['independent_middle']==1
    print(json.dumps(dict(key=key,cap=cap,length=d,excess=costs,cert=cert,negative=neg,
                     proof=inv.measure,audit=report,ids=sorted(i for i in V if x[i]!=a[i]),
                     discovery=p.discovery,grounding=inv.discovery,work=w),sort_keys=True),flush=True)
def main(folders):
    def saved(f):return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}
    refs=saved('buffer881/data.log')
    fixes=saved('cooccur915/main.log')
    solutions=saved('routes920/main.log')
    detours={r['key']:r for r in map(json.loads,(E.parent/'lifts935/main.log').read_text().splitlines()) if not r['both']}
    with reader() as binary:
        for key,end,ids,src in sources(folders):
            if key not in detours:continue
            gc.collect()
            assert ids==refs[key]['refs']
            p=SourceSpace(*src,binary)
            inv=Reader(p,binary)
            check(p,inv,src,refs[key],solutions[key],fixes[key],detours[key])
            del inv,p
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
