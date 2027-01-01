from buffer881 import gc,json,Path,sys,sources,reader,SourceSpace,Grounded,instance
from logic914 import *
from source_laws import direct_rules
from call_paths import clauses,provenance,supported
from call_inventory import implications
from repair_rules import toggle
from observer922 import parse,reader as two
E=Path(__file__).parent

def control(binary):
    input=[b'fn a(){ f(); }\n',b'#[cfg(unix)] fn f() {}\n',b'#[cfg(not(unix))] fn f() {}\n',b'#[cfg(test)] fn g() {}\n']
    donors=[[True]*4,[True]*4]
    mixed={0,1,3}
    for mode in ['--both','--unix','--nonunix']:
        w=Budget()
        items=parse(binary,input,w,mode)
        assert [w[t] for t in ['yes','no','other','items']]==[1,1,1,4]
        fs={'x':'p'}
        dec,arcs,req=graph(['p']*4,items,fs)
        back=Paths(dec,arcs,w)
        laws=supported(provenance(dec,arcs,w),req,donors,w)
        key=(0,'p','f',('call',0))
        assert key in laws and (bool(back.origins(*key[1:],mixed))==(mode!='--nonunix'))

def study(p,inv,z,old,new,binary):
    code,V,B,F,D,K,_=instance(p,inv)
    assert code==z['code'] and sorted(V)==z['V'] and json.loads(json.dumps([B,F,D,K]))==[z[t] for t in ['B','F','D','K']]
    paths=[p for p,q,n in K]
    flags={i:q for i,(_,q,_) in enumerate(K)}
    seeds=[{i:i in s for i in V} for s in map(set,z['inputs'])]
    masks=[labels(x,flags) for x in seeds]
    donors=[[j in m for j in flags] for m in masks]
    atlas=p.a.atlas
    streams=dict(zip(atlas.paths,atlas.streams,strict=True))
    blobs=[streams[path][i][1] for path,i,*_ in p.chunks]
    r=dict(key=z['key'],grounding=inv.discovery)
    c=r['baseline']=Budget()
    c.charge('live',128)
    assert parse(binary,blobs,c,'--both')==inv.observations
    allnew=set()
    for mode in ['--unix','--nonunix']:
        w=Budget()
        w.charge('live',128)
        items=parse(binary,blobs,w,mode)
        assert all(Counter(a)<=Counter(b) for a,b in zip(items,inv.observations,strict=True))
        dec,edges,req=graph(paths,items,inv.files)
        back=Paths(dec,edges,w)
        laws=supported(provenance(dec,edges,w),req,donors,w)
        direct=list(direct_rules(p.chunks,items,inv.files,donors))
        graphrows=clauses(p.chunks,laws,w)-set(F)
        bare={row for j,ids in direct for row in implications(p.chunks,j,ids)}-set(F)
        rows=sorted(graphrows|bare)
        allnew.update(rows)
        assert all(valid(x,rows) for x in seeds)
        m=Models(V,F,seeds,w)
        cases=[]
        for row in rows:
            x=m.find({-t for t in row})
            if x is None:continue
            active=labels(x,flags)
            bad=[k for k in laws if k[0] in active and not back.origins(*k[1:],active)]
            fails=[(j,h) for j,h in direct if j in active and not set(h)&active]
            assert bad or fails
            w.charge('answer',len(x)+len(bad)+len(fails),2000000)
            cases.append(dict(row=row,bits=sorted(i for i in V if x[i]),bad=bad,direct=fails))
        d=dict(work=w,graph=len(graphrows),bare=len(bare),extra=rows,laws=len(laws),direct=len(direct),
               skipped=len(req)-len(laws),lost=len(set(inv.laws)&set(req)-set(laws)),failures=cases)
        def evaluate(a,steps,split):
            x=a.copy()
            visits=[]
            for t in range(len(steps)+1):
                assert valid(x,F)
                active=labels(x,flags)
                bad=sum(1 for k in laws if k[0] in active and not back.origins(*k[1:],active))
                fails=sum(1 for j,h in direct if j in active and not set(h)&active)
                w.charge('evaluate',len(laws)+len(direct)+len(V)+len(K)+sum(map(len,F)))
                assert bool(bad+fails)==(not valid(x,rows))
                visits.append((bad,fails))
                if t<len(steps):x=toggle(x,steps[t])
            return dict(visits=visits,middle=visits[split])
        for tag in ['old','size']:
            for name,s in [('base',old[tag]['samples'][0]),('co',new[tag])]:
                start={i:i in new['start'] for i in V}
                if name=='base':
                    from route_components import endpoints
                    start=endpoints(V,set(F),flags,*masks,w)[0]
                d[name+tag]=evaluate(start,s['steps'],s['split'])
        if r['key']==16:
            d['mount']=[j for j,path,name,sig in dec if name=='cmd_mount' and sig==('call',5)]
            assert (253 in d['mount'])==(mode=='--nonunix') and (255 in d['mount'])==(mode=='--unix')
        r[mode]=d
    r['allnew']=sorted(allnew)
    return r

def main(folders):
    def saved(f):return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}
    refs=saved('buffer881/data.log')
    priors=saved('choose898/main.log')
    solutions=saved('routes920/main.log')
    with reader() as binary, two() as filtered:
        control(filtered)
        for key,end,ids,src in sources(folders):
            gc.collect()
            assert ids==refs[key]['refs']
            p=SourceSpace(*src,binary)
            inv=Grounded(p,binary)
            print(json.dumps(study(p,inv,refs[key],priors[key],solutions[key],filtered),sort_keys=True),flush=True)
            del p,inv
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
