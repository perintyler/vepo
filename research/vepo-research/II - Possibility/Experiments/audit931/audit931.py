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
from collections import defaultdict
from observer922 import parse as view,check_positions,reader as two
from unix922 import control,direct_rules,implications,provenance,supported
from cross927 import CrossRoute
from winner930 import HubRoute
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
        groups=defaultdict(list)
        chunks=self.problem.chunks
        for j in sorted(m):groups[chunks[j][0]].append(j)
        joint={}
        for mode,(items,dec,edges,laws,direct) in self.views.items():
            w2=self.stats[mode]
            back=self.lookup[mode]
            pending=[]
            for path,ids in groups.items():
                key=(image[path],tuple(ids))
                if key not in self.done:
                    pending.append(key)
            for offset in range(0,len(pending),8):
                batch=pending[offset:offset+8]
                parsed=view(self.two,[b for b,_ in batch],w2,mode)
                check_positions([ids for _,ids in batch],chunks,items,parsed)
                w2.charge('parses',len(parsed))
                w2.charge('live',128)
            for j,h in direct:
                w2.charge('direct',1+len(h))
                if j in m:assert set(h)&m
            for k in laws:
                w2.charge('offered',1)
                j=k[0]
                if j not in m:continue
                assert back.origins(*k[1:],m)
                d=sum(1<<q for q,subset in enumerate(here) if j in subset and back.origins(*k[1:],subset))
                w2.charge('active',1)
                if not d:
                    w2.charge('unsupported',1)
                    self.example.setdefault(mode,[w['boundaries'],k])
                if k in joint:
                    w.charge('common',1)
                    if joint[k] and d and not d&joint[k]:
                        w.charge('disjoint',1)
                        self.example.setdefault('disjoint',[w['boundaries'],k])
                joint[k]=d
        self.done.update((image[p],tuple(ids)) for p,ids in groups.items())
        if not self.combined:return result
        for j,p,name,sig in self.laws:
            w.charge('queries',1)
            if j not in m:continue
            count=sum(bool(self.back.origins(p,name,sig,h)) for h in here if j in h)
            assert count in (1,2)
            w['shared' if count==2 else 'single']+=1
        return result

def check(p,inv,src,z,r,fix,unix,combined):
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
    inv.combined=combined
    paths=[path for path,q,n in K]
    donors=[[j in mask for j in obs] for mask in ds]
    streams=dict(zip(p.a.atlas.paths,p.a.atlas.streams,strict=True))
    blobs=[streams[path][i][1] for path,i,*_ in p.chunks]
    inv.views={}
    conditional=set()
    for mode in ['--unix','--nonunix']:
        items=view(inv.two,blobs,w,mode)
        assert all(Counter(a)<=Counter(b) for a,b in zip(items,inv.observations,strict=True))
        dec,edges,req=graph(paths,items,inv.files)
        laws=supported(provenance(dec,edges,w),req,donors,w)
        direct=list(direct_rules(p.chunks,items,inv.files,donors))
        conditional.update(clauses(p.chunks,laws,w)-set(F))
        conditional.update({row for j,ids in direct for row in implications(p.chunks,j,ids)}-set(F))
        inv.views[mode]=(items,dec,edges,laws,direct)
    assert conditional==set(map(tuple,unix['allnew']))
    hard=inv.rows=set(F)|conditional|(extra if combined else set())
    a,b,cap=endpoints(V,hard,obs,*ds,w)
    assert sorted(i for i in a if a[i])==r['start'] and sorted(i for i in b if b[i])==r['end']
    cap=minimum_total_bound(a,b,hard,cap,w)
    cls=SaturatedRoute
    if z['key']==16:
        if combined:
            assert cap==114
            cap=115
            cls=CrossRoute
        else:cls=HubRoute
    assert cap==r['peak']
    route=cls(a,b,hard,cap,w)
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
        assert sum(map(len,s['steps']))==sum(a[i]!=b[i] for i in V)==r['distance']
        assert max(map(len,s['steps']))==cap
        assert all(len(set(row))==len(row)>0 for row in s['steps'])
        assert abs(2*s['target']-r['distance'])<=1
        inv.done=set()
        inv.example={}
        inv.stats={mode:Budget() for mode in inv.views}
        inv.lookup={mode:Paths(vals[1],vals[2],inv.stats[mode]) for mode,vals in inv.views.items()}
        inv.back=Paths(dec,edges,inv.measure)
        inv.tracking=True
        report=audit(p,inv,images,route,mid,s['steps'],s['split'],D)
        inv.tracking=False
        assert report['boundaries']==inv.measure['boundaries'] and inv.measure['independent_middle']==1
        assert report['middle']['image']==fingerprint(files)
        print(json.dumps(dict(key=r['key'],tag=tag,prices=price,proof=inv.measure,reading=reading,
              combined=combined,views=inv.stats,example=inv.example,mapping=code,work=w,audit=report,discovery=p.discovery,grounding=inv.discovery,parsing=inv.parsing),sort_keys=True),flush=True)
def main(folders):
    def saved(f):return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}
    refs=saved('buffer881/data.log')
    fixes=saved('cooccur915/main.log')
    unix=saved('unix922/main.log')
    solutions=[saved('world925/'+name+'.log') for name in ['unix','both']]
    for i,folder in enumerate(['solve930','cross927']):
        solutions[i][16]=saved(folder+'/main.log')[16]
    with reader() as binary,two() as binary2:
        control(binary2)
        for key,end,ids,src in sources(folders):
            gc.collect()
            assert ids==refs[key]['refs']
            p=SourceSpace(*src,binary)
            inv=Reader(p,binary)
            inv.two=binary2
            for i,results in enumerate(solutions):
                check(p,inv,src,refs[key],results[key],fixes[key],unix[key],bool(i))
            del inv,p
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
