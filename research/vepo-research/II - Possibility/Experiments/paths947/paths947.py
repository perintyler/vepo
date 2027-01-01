from buffer881 import gc,json,Path,sys,sources,reader,SourceSpace,Grounded,instance
from logic913 import Budget,Paths,graph,Counter
from study915 import filter_laws
from call_paths import clauses
from route_components import endpoints
from route_saturation import minimum_total_bound,SaturatedRoute
from route_audit import audit
from repair_rules import valid,labels,toggle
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
def prove(a,b,F,obs):
    logs=[]
    data=list(map(json.loads,(E.parent/'front945/main.log').read_text().splitlines()))[1:]
    for e,r in enumerate(data,1):
        x,y=[{i:i in vals for i in a} for vals in [r['start'],r['end']]]
        steps=r['steps']
        assert r['e']==e and r['certified']
        assert max(map(len,steps))==r['peak']==[112,110,48][e-1]
        assert sum(map(len,steps))==586+e==sum(x[i]!=y[i] for i in x)
        assert labels(x,obs)==labels(a,obs) and labels(y,obs)==labels(b,obs)
        u=x
        assert valid(u,F)
        w=Budget()
        for step in steps:
            w.charge('control',len(x)+sum(map(len,F)))
            assert len(set(step))==len(step)>0 and set(step)<=set(x)
            u=toggle(u,step)
            assert valid(u,F)
        assert u==y
        j=next(k for k,s in enumerate(steps) if 156 in s)
        z=x
        for k,s in enumerate(steps):
            if k!=j:z=toggle(z,s)
        delta=labels(z,obs)^labels(y,obs)
        assert z!=y and (delta or not valid(z,F))
        logs.append((586+e,x,y,steps,j,dict(step=j,legal=valid(z,F),wrong=len(delta),example=min(delta,default=None))))
    return logs
from types import SimpleNamespace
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
    dec,edges,req=graph([p for p,q,n in K],inv.observations,inv.files)
    for length,x,y,steps,idx,negative in prove(a,b,hard,obs):
        gc.collect()
        route=SimpleNamespace(start=x,end=y)
        mid=x
        for step in steps[:idx+1]:mid=toggle(mid,step)
        inv.measure=Budget()
        inv.done=set()
        inv.example={}
        inv.stats={mode:Budget() for mode in inv.views}
        inv.lookup={mode:Paths(vals[1],vals[2],inv.stats[mode]) for mode,vals in inv.views.items()}
        inv.back=Paths(dec,edges,inv.measure)
        inv.tracking=True
        report=audit(p,inv,images,route,mid,steps,idx+1,D)
        inv.tracking=False
        assert report['boundaries']==inv.measure['boundaries'] and inv.measure['independent_middle']==1
        assert report['boundaries']==1+len(steps)
        print(json.dumps(dict(key=r['key'],length=length,negative=negative,proof=inv.measure,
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
            if key!=16:continue
            gc.collect()
            assert ids==refs[key]['refs']
            p=SourceSpace(*src,binary)
            inv=Reader(p,binary)
            inv.two=binary2
            for i,results in [(1,solutions[1])]:
                check(p,inv,src,refs[key],results[key],fixes[key],unix[key],bool(i))
            del inv,p
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
