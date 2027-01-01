from extend617 import *
from mixed_callers import choose,Infeasible
from types import SimpleNamespace
from fractions import Fraction
def instance():
    path=here.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    K,n,_,V,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
    p=SimpleNamespace(chunks=K,a=SimpleNamespace(source=set(V),gates={},total=n))
    L,N=[{j for j in H if mask[j]} for mask in R]
    return SimpleNamespace(problem=p,clauses=list(map(tuple,C)),older=L,newer=N),R
def compare():
    inv,R=instance()
    p=inv.problem
    K=p.chunks
    print('indices',K[1601][:5],K[1597][:5],1597 in inv.newer)
    old={r[1]:Fraction(int(r[2]),p.a.total) for r in map(str.split,(here.parent/'physical615/suite.log').read_text().splitlines()) if r[0]=='ok'}
    for tag,on,g in [('new',set(),{j:K[j][4] for j in inv.newer}),('allnew',inv.newer,{})]:
        for remove in [False,True]:
            w=Work()
            branch=SimpleNamespace(**vars(inv))
            clauses=[tuple([t]) for t in K[1597][2:4]]
            if not remove:branch.clauses=inv.clauses+clauses
            try:
                obj,raw,x,actual=choose(branch,g,on if remove else on|{1601},{1601} if remove else set(),work=w)
            except (OverflowError,Infeasible) as e:
                print('stop',tag,remove,type(e).__name__,str(e),dict(w))
                continue
            mask=labels(K,x)
            assert obj>=old[tag] and (not mask[1601] or mask[1597])
            print('cost',tag,remove,float(obj),float(obj-old[tag]),'equal',obj==old[tag],mask[1601],mask[1597],len(actual),dict(w))
            print('model',tag,remove,hex(sum(1<<j for j,v in x.items() if v)))
if __name__=='__main__':compare()
