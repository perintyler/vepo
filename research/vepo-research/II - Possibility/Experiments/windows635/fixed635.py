from pathlib import Path
import json,subprocess,struct
from hashlib import sha256
from types import SimpleNamespace
import gc,sys,traceback
from pairs347 import pairs
from source_ordinal import Atlas,injective,quotient,digest
from attachment_check import SOURCE,modules
from item_family import segments,relation
from attached_rules import derive
from attached_inverse import invert,lift,observe
from attached_ordinal import fingerprint
from occurrence_counts import terms
from translate_callers import Translator,Grounded,Inventory,reader,Work,require
from rust_screen import Screen
from call_inventory import reparse
from collections import Counter
def checkpins():
    root=Path(__file__).parent.parent
    for path,expect in [
        ('midpoint174/history.txt','b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1'),
        ('obligations11/sources.json','9d71e905f91ad30387f1629f8eda3d9a9ed70ccd9d6ea16d88b97520305ad813'),
        ('search14/sources.json','302bb32f9b75893e42be76e63964c476d619f24941a218c187cee86360a56cd6')]:
        require(sha256((root/path).read_bytes()).hexdigest()==expect)
def cases():
    checkpins()
    data=list(pairs())
    require(len(data)==8)
    require(sum(sum(map(len,v.values())) for v in [data[0][2]]+[z[3] for z in data])<96*1024**2)
    for row in data:yield row
    yield 16,0,data[-2][2],data[-1][3]
class Raw:
    materialize=Atlas.materialize
    validate=Atlas.validate
    def __init__(self,old,new,w):
        self.paths,V,self.streams=segments(old,new,w)
        for state in (old,new):
            require(set(modules(state).values())=={p for p,b in state.items() if b and SOURCE.fullmatch(p)})
        injective(self.streams,len(V),w)
        self.ids=set(range(1,len(V)+1))
        self.clauses=relation(old,new,self.paths,self.streams,w)
        self.rep,self.reduced=quotient(self.ids,self.clauses,w)
from attached_rules import forest,project,fixed_points,TRUE
from attached_inverse import satisfies
from attachment_check import ROOT
from caller_projection import eliminate
from functools import cache
from collections import defaultdict
from donor_response import labels
def all_gates(atlas,parents):
    memo={}
    last=max(atlas.ids)
    def either(seq):
        row=set(seq)-{-TRUE}
        if TRUE in row or any(-i in row for i in row):return TRUE
        if not row:return -TRUE
        if len(row)==1:return next(iter(row))
        return memo.setdefault(tuple(sorted(row)),last+len(memo)+1)
    @cache
    def reach(path):
        if ROOT.fullmatch(path):return TRUE
        by=defaultdict(set)
        for parent,t in sorted(parents[path]):by[parent].add(t or TRUE)
        require(by)
        return either(-either([-reach(p),-either(G)]) for p,G in by.items())
    for p in atlas.paths:
        if SOURCE.fullmatch(p):reach(p)
    return {v:t for t,v in memo.items()}
def invisible(a,image):
    return {v for v,P in a.occ.items() if not any(p in image or ROOT.fullmatch(p) for p in P)}
def rules(rows,H,w):
    rem,R,A=eliminate(H,rows,w,1000000)
    require(not rem)
    return [(i,[tuple(t for t in r if t!=i) for r in positive]) for i,positive in reversed(A)],R
def existential(a,old,new,w):
    a.occ,parents=forest(a.atlas)
    a.source=set(a.occ)
    a.rows,a.archive=project(set(a.atlas.rep.values())-a.source,a.atlas.reduced,w)
    require(all(abs(t) in a.source for row in a.rows for t in row))
    a.gates=all_gates(a.atlas,parents)
    a.clauses=fixed_points(a.rows,{},a.gates,[])
    L,R=[invisible(a,observe(a.atlas.paths,state,w)) for state in (old,new)]
    common=L&R
    last,rows=rules(a.rows,common,w)
    a.rules=rules(rows,L-common,w)[0]+rules(rows,R-common,w)[0]+last
    print("invisible",len(L),len(R),len(common),len(a.rules))
def build(old,new):
    w=Work()
    a=SimpleNamespace(atlas=Raw(old,new,w))
    existential(a,old,new,w)
    chunks=[(*z,0) for z in terms(a)]
    screen=Screen(a,chunks,old,new,w)
    C=a.clauses+screen.imports+screen.collisions
    mapping=digest([fingerprint(old),fingerprint(new),chunks,C])
    print('model',mapping,len(a.atlas.ids),len(a.source),len(a.gates),len(chunks),len(C),dict(w))
    return SimpleNamespace(old=old,new=new,a=a,chunks=chunks,screen=screen,clauses=C,mapping=mapping)
def restore(p,projection,ids,inv,ground):
    w=Work()
    x=projection.witness(ids,w)
    a=p.a
    full=lift(a.atlas,{j:x[j] for j in a.source},a.archive)
    files=observe(a.atlas.paths,a.atlas.materialize(full),w)
    steps,_=rules(a.rows,invisible(a,files),w)
    z,back=invert(a.atlas,files,a.source,steps,a.archive,w)
    for j,args in a.gates.items():z[j]=satisfies(args,z)
    require(all(satisfies(c,z) for c in inv.clauses))
    require(labels(p.chunks,z)==labels(p.chunks,x))
    print('hidden_changes',sum(x[i]!=z[i] for i in x))
    screen=p.screen.verify(files,x,w)
    calls=reparse(files,inv.records,p.chunks,x,w)
    if ground:
        ordered=sorted(files)
        require(sum(map(len,files.values()))<=40000000)
        data=b''.join(struct.pack('<I',len(files[p]))+files[p] for p in ordered)+bytes(4)
        output=subprocess.check_output([inv.binary],input=data)
        require(len(output)<=80000000)
        records=[l for l in output.decode().splitlines() if l.startswith("file ")]
        errors=[(p,l) for p,l in zip(ordered,records,strict=True) if l!="file 0"]
        for path,line in errors:
            stream=a.atlas.streams[a.atlas.paths.index(path)]
            print("syntax",path,line,len(files[path]),len(stream),[j for j,(g,_) in enumerate(stream) if g and full[abs(g)]==(g>0)])
    grounded=inv.verify(files,x) if ground else {}
    print('image',ground,len(files),sum(map(len,files.values())),fingerprint(files),screen,calls,dict(grounded),dict(w))
def run(binary,r,s,old,new):
    stage="build"
    try:
        print('case',r,s)
        p=build(old,new)
        stage="laws"
        a=Inventory(p)
        b=Grounded(p,binary)
        print("laws",len(a.older|a.newer),len(a.clauses),len(b.clauses),dict(b.discovery))
        stage="translate"
        t=Translator(a,b)
        adj=t.before
        masks=[]
        for donor in [old,new]:
            image=observe(p.a.atlas.paths,donor,Work())
            z,_=invert(p.a.atlas,image,p.a.source,p.a.rules,p.a.archive,Work())
            for j,args in p.a.gates.items():z[j]=satisfies(args,z)
            require(all(satisfies(c,z) for c in b.clauses))
            masks.append(sorted(i for i in z if z[i]))
        doc=[r,s,sorted(adj.variables),a.clauses,b.clauses[len(a.clauses):],sorted(adj.observations.items()),masks]
        require(b.clauses[:len(a.clauses)]==a.clauses)
        text=json.dumps(doc,separators=(',',':'))
        require(len(text)<12000000)
        print("data",text)
        print("compiled",t.mapping,t.work)
        proof=[t.labels,t.source.order,t.source.dag.nodes[t.source.root],t.target.dag.nodes[t.target.root],t.decoder.order,t.decoder.seed,t.decoder.tests.nodes,t.decoder.roots,t.histogram]
        print("proof",r,s,digest(proof),sorted(t.histogram.items()))
        H=t.histogram
        print("front",r,s,len(t.decoder.order),t.source.total,t.target.total,H[0],max(H),sum(k*v for k,v in H.items()),t.decoder.seed.bit_count(),max(t.decoder.depths.values()),t.work["synthesis"]["pairs"],t.work["decoder"]["gates"])
        S,T,j=t.select(0)
        print("demo",len(S),len(T),len(S^T),j)
        stage="source"
        restore(p,t.before,S,a,False)
        stage="target"
        restore(p,t.after,T,b,True)
        return "verified"
    except (OverflowError,ValueError,AssertionError,KeyError) as exc:
        print('refused',stage,type(exc).__name__,str(exc)[:200],[(Path(z.filename).name,z.lineno) for z in traceback.extract_tb(exc.__traceback__)])
        return stage
if __name__=='__main__':
    counts=Counter()
    with reader() as binary:
        for r,s,old,new in cases():
            gc.collect()
            result=run(binary,r,s,old,new)
            print("verdict",r,s,result)
            counts[result]+=1
    print("summary",counts)
