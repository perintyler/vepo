from charge695 import *
def tiny(p,V,U,opts,x):
    owner={}
    seen=set(V)
    for i in sorted(U):
        j,h,c=opts[i]
        t={j}|h
        if any(scope(p.obs[k])&seen for k in t):return False
        for k in t:
            seen.update(scope(p.obs[k]))
            path=p.chunks[k][0]
            if owner.setdefault(path,p.chunks[j][0])!=p.chunks[j][0]:return False
    if not whole(x,U,p.base):return False
    if any(len(scope(q)&U)>1 for q in p.obs.values()):return False
    return True
def pack(p,x,V,b,opts):
    best=set()
    w=Work()
    for k in range(120):
        order=sorted(opts)
        if k:Random(695+k).shuffle(order)
        U=set()
        for i in order:
            w.charge("conflicts",len(p.base)+len(p.obs))
            if tiny(p,V,U|{i},opts,x):U.add(i)
        if len(U)>len(best):best=U
    print("best",len(best),sorted(best),dict(w))
    return best
def audit(p,x,V,b,U,opts):
    assert tiny(p,V,U,opts,x)
    w=Work()
    for i in U:
        j,h,c=opts[i]
        assert j not in p.callers and all(k not in p.callers for k in h)
        assert {l for l,r in p.obs.items() if truth(x,{i},r)}=={j}
        assert all(p.chunks[k][0] not in b for k in h|{j})
        assert all(p.chunks[k][2]>p.chunks[j][2] for k in h)
        assert c<=p.callers.keys()
        assert simplify_units(sorted(p.final|signed({k:p.obs[k] for k in h|c|{j}},p.active^{j})),w) is None
    print('audit',dict(w))
if __name__=='__main__':
    args=params()
    opts=costs(*args)
    U=pack(*args,opts)
    audit(*args,U,opts)
