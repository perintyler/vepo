from source_space import SourceSpace
from source_laws import Grounded
from source_lift import instance, audit_mask
from attached_inverse import invert, observe, satisfies
from attached_ordinal import fingerprint
from repair_rules import valid
from effect_prices import witness
from rust_observations import reader
from edit_frontier import frontier, supported
from factored_spectrum import FactoredSpectrum
from factored_query import Slice
from effect_spectrum import Budget
from defect833 import full
from pack835 import full as fast
from trim826 import solve
from pathlib import Path
import sys,json,hashlib,traceback,gc
E=Path(__file__).parent

def fetch(folder,ref,ix):
    out={}
    for p,h in ix[ref].items():
        b=(folder/h).read_bytes()
        assert hashlib.sha256(b).hexdigest()==h
        out[p]=b
    return out

def error(exc):
    frame=traceback.extract_tb(exc.__traceback__)
    return [type(exc).__name__,str(exc),[(Path(e.filename).name,e.lineno) for e in frame[-5:]]]

def examine(problem,inv,images,j,out):
    a=problem.a
    mapping,V,B,F,D,K,extra=instance(problem,inv)
    out.update(mapping=mapping,variables=len(V),base=len(B),hard=len(F),callers=len(D),labels=len(K),extra=len(extra))
    work=Budget()
    out.update(stage="inverse",work=work)
    x,_=invert(a.atlas,images[j],a.source,a.rules,a.archive,work)
    for i,r in a.gates.items():x[i]=satisfies(r,x)
    assert x.keys()==V
    out.update(active=sorted(i for i in x if x[i]),base_valid=valid(x,B),hard_valid=valid(x,F))
    if not out['base_valid']:return
    args=x,B,F,D,K
    z=measure(args,out)
    if z is None:return
    y,d,k,b,n=z
    out.update(stage='pin',selected=[k,b,n],ids=sorted(y))
    cost,u,v,ctrl=witness(*args,y,d)
    assert cost[1:]==(b,d)
    out.update(stage='audit',cost=cost,direct=ctrl)
    audit=audit_mask(problem,inv,u,F,D,K,{i for i in u if u[i]!=v[i]},cost)
    assert audit['input_image']==fingerprint(images[j])
    out.update(stage='verified',audit=audit,novel=audit['source']['image'] not in [fingerprint(img) for img in images])

def measure(args,out):
    out['stage']='spectrum'
    z=FactoredSpectrum(*args,delay=2)
    out.update(compile=z.work,arithmetic=z.arithmetic)
    if not z.counts:
        out['stage']='empty'
        return
    d=min(z.counts,key=lambda i:(-z.counts[i],i))
    out.update(d=d,layers=len(z.counts),total=sum(z.counts.values()),population=z.counts[d])
    b=[n for p,t,n in args[-1]]
    out['stage']='price'
    tables={}
    for key,fn in [('full',full),('fast',fast)]:
        w=out[key]=Budget()
        try:tables[key]=fn(z,w,b)
        except OverflowError as exc:out[key+'_limit']=str(exc)
    if len(tables)==2:assert tables['full']==tables['fast']
    if tables:out['cheapest']=next(iter(tables.values()))[d]
    out.update(stage='frontier',query=Budget())
    f=None
    try:
        f=frontier(z,d,b,out['query'])
        assert f
        out.update(front=[p[:3] for p in f],unsupported=sorted(set(range(len(f)))-supported(f)))
        if tables:assert f[-1].bill==out['cheapest'][0]
    except OverflowError as exc:out['query_limit']=str(exc)
    out.update(stage='control',baseline=Budget())
    try:
        q=Slice(z,d)
        out['prep']=q.work
        ctrl=solve(q,b,None,out['baseline'])
        out['control']=[r[:3] for r in ctrl]
        if f is not None:assert out['control']==out['front']
    except OverflowError as exc:out['control_limit']=str(exc)
    if f is not None:
        k,bill,n,y=f[len(f)//2]
        return y,d,k,bill,n

def cases(folder,binary):
    refs=(E/'pins.txt').read_text().splitlines()
    ix=json.loads((E/'sources.json').read_text())
    for i in range(0,len(refs),2):
        pins=refs[i:i+2]
        sources=[fetch(folder,p,ix) for p in pins]
        yield i,pins,sources

def main(folder):
    with reader() as binary:
        for i,pins,sources in cases(folder,binary):
            gc.collect()
            summary=dict(key=119+12*i,refs=pins,files=list(map(len,sources)),stage='space')
            try:
                problem=SourceSpace(*sources,binary)
                summary.update(stage='providers',discovery=problem.discovery)
                inv=Grounded(problem,binary)
                images=[observe(problem.a.atlas.paths,s,Budget()) for s in sources]
                summary.update(stage='inputs',providers=inv.discovery,parse=inv.parsing,results=[])
                for j in range(2):
                    out=dict(donor=j)
                    summary['results'].append(out)
                    try:examine(problem,inv,images,j,out)
                    except (OverflowError,ValueError,RecursionError) as exc:out['error']=error(exc)
            except (OverflowError,ValueError,RecursionError) as exc:summary['error']=error(exc)
            print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
