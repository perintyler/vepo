from coverage673 import *
from formula636 import formulas
from sample666 import signed
from region671 import cubes
from audit671 import whole,truth
def block(x,A,F,d,w):
    forced={}
    for j,t in d.items():
        a=set(t)-{TRUE}
        if all(holds(x,k) for k in a):
            for i in a:forced.setdefault(i,j)
        elif len(a)==1:forced.setdefault(-next(iter(a)),j)
    fails=sorted((tuple(r) for r in F-A if not valid(x,[r])),key=lambda r:(sum(-i not in forced for i in r),len(r),r))
    for r in fails[:64]:
        use={forced[-i] for i in r if -i in forced}
        use.update(j for j,t in d.items() if set(map(abs,t))&set(map(abs,r)))
        pin=signed({j:d[j] for j in use},labels(x,d))
        if simplify_units(sorted(F|pin),w) is None:
            assert valid(x,pin)
            return r,pin,sorted(use)

def test(k,x,form,types):
    A,F=form['A'],form['F']
    assert valid(x,A)
    d=types['maps']
    w=Meter()
    K=[(j,r,1) for j,r in d.items()]
    blockdoc=block(x,A,F,d,w)
    for name,g in [('all',A)]+([('change',A|blockdoc[1])] if blockdoc else []):
        doc=cubes(x,g,K,types['callers'],w)
        for t,(free,ids) in enumerate(doc):
            assert whole(x,free,g)
            if t:
                D=list(d.values()) if t==1 else list(types['callers'].values())
                assert len(ids)==len(free)
                for i,j in ids:
                    assert set(map(abs,truth(x,free,D[j])))=={i}
        print("cube",k,name,[len(f) for f,ids in doc],dict(w),blockdoc and (blockdoc[0],blockdoc[-1][:12]))
if __name__=='__main__':
    V,form,types=inputs()
    ex=next(e for p,_,_,_,_,e in formulas() if p==(16,0))
    for k,y in enumerate(ex):test(10+k,{i:i in y for i in V},form,types)
    for p,j,_,_,_,_,x,r in samples():
        if p==(16,0):test(j,x,form,types)
