from scan636 import *
from formula636 import formulas
from repair636 import inspect_cases
from price_pruning import refuted
from preference_cores import simplify_units
def model(V,C,clause,examples,w):
    state=simplify_units(C+[(-t,) for t in clause],w)
    if not state:return None
    fixed,R=state
    def ok(X):return all(satisfies(row,X) for row in C) and not satisfies(clause,X)
    for example in examples:
        X={i:i in example for i in V}
        X.update({abs(t):t>0 for t in fixed})
        if ok(X):return X
    live=set(V)-set(map(abs,fixed))
    pending,tail,archive=eliminate(live,R,w,1000000)
    require(not pending and not tail)
    X={abs(t):t>0 for t in fixed}
    for i,rows in reversed(archive):
        X[i]=False
        X[i]=any(not satisfies(c,X) for c in rows)
    require(set(X)==set(V) and ok(X))
    return X
def prove(binary,r,s,old,new,V,C,extra,guards,examples):
    a=SimpleNamespace(atlas=Raw(old,new,Work()))
    existential(a,old,new,Work())
    require(set(V)==a.source|a.gates.keys())
    for layer,theory in enumerate([C,C+extra]):
        w=Work()
        proof=refuted(theory,[tuple(-t for t in c) for c in guards],w)
        print("refuted",r,s,layer,len(guards),sum(proof),dict(w))
        for c,blocked in zip(guards,proof,strict=True):
            if blocked:continue
            w=Work()
            try:
                x=model(V,theory,c,examples,w)
            except (ValueError,OverflowError) as exc:
                print("unknown",r,s,layer,c,str(exc))
                continue
            require(x is not None)
            full=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
            image=observe(a.atlas.paths,a.atlas.materialize(full),w)
            paths=sorted(image)
            result=parse(binary,[image[p] for p in paths])
            failed=[p for p,t in zip(paths,result,strict=True) if t<0]
            print('witness',r,s,layer,c,fingerprint(image),failed)
            require(failed)
if __name__=="__main__":
    doc=inspect_cases()
    with shapes() as binary:
        for (r,s,old,new),(pair,V,C,E,D,ex) in zip(cases(),formulas(),strict=True):
            require((r,s)==pair)
            if doc[pair]:prove(binary,r,s,old,new,V,C,E,doc[pair],ex)
