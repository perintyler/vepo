from direct327 import *
def choose(C,w):
    _,order=study(C,w)
    probes=sorted(set(order[-6:]+reachscore(support(C),C,w)[:1]))
    options=[]
    for u in probes:
        measures=[study(r,w)for r in branches(C,u,w)]
        w.charge('orders',2,200)
        options.append((score([m[0]for m in measures]),u))
    print("probe",len(options),min(options),w,flush=True)
    return min(options)[1]
def simplify(C,path,w):
    R=C;fixed=set()
    pending=set(path)
    while pending:
        fixed.update(pending)
        assert not any(-v in fixed for v in fixed)
        out=set()
        pending=set()
        for c in R:
            w.charge('propagate',len(c))
            T=set(c)
            if T&fixed:continue
            r=tuple(x for x in c if -x not in fixed)
            assert r
            if len(r)==1:pending.add(r[0])
            else:out.add(r)
        R=tuple(sorted(out))
    return fixed,R
