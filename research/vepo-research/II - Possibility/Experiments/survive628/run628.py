from guard628 import *
import ground620 as g
import gc

def inputs628(name):
    V,C,D,L,N=inputs()
    if name=='parse':inv=g.load_fields()[0]
    elif name=='direct':inv=g.problem(False)[0]
    elif name=='wide':inv=g.problem(True)[0]
    elif name=='ground':inv=g.contract()[0]
    else:raise ValueError()
    assert set(V)==inv.problem.a.source and L==inv.older and N==inv.newer
    assert set(C)<=set(inv.clauses)
    return V,inv.clauses,D
def projected(name,exact,limit=40,reverse=False,split=(),transpose=1000000):
    V,C,D=inputs628(name)
    w=Work()
    v=Work()
    mark=(name,exact,limit,reverse,split,transpose)
    print('start',*mark,len(C))
    try:
        Q,A=project(V,C,D,w,exact,limit)
        Z={abs(t) for r in Q for t in r}|{offset+j for j in D}
        M={j:(offset+j,TRUE) for j in D}
        assert all(abs(k)-offset in D for k in split)
        val=fiber(Z,list(Q)+[(k,) for k in split],M,True,v,transpose=transpose,reverse=reverse)
        print('count',*mark,val,log2(val))
        return val
    except OverflowError as exc:print('limit',*mark,str(exc))
    finally:print('work',dict(w),dict(v))
if __name__=='__main__':
    for exact in [False,True]:
        for layer in ['ground','direct','wide','parse']:
            gc.collect()
            projected(layer,exact)
