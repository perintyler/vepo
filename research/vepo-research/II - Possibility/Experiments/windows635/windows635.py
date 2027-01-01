from pathlib import Path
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
        self.rep,_=quotient(self.ids,self.clauses,w)
def build(old,new):
    w=Work()
    a=SimpleNamespace(atlas=Raw(old,new,w))
    a.source,a.gates,a.clauses,a.rules,a.archive=derive(a.atlas,w)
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
    z,back=invert(a.atlas,files,a.source,a.rules,a.archive,w)
    require(back==full and all(z[j]==x[j] for j in a.source))
    screen=p.screen.verify(files,x,w)
    calls=reparse(files,inv.records,p.chunks,x,w)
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
        print("compiled",t.mapping,t.work)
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
