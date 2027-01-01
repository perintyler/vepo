from charge695 import *
def lifted(p,x,i,k,v,w):
    z=toggle(x,{i})
    for c,d,m in p.records:
        y=toggle(z,m^{v})
        w.charge('lift',sum(map(len,p.final))+4*len(p.obs))
        if not valid(y,p.final) or labels(y,p.obs)!=labels(z,p.obs)^d^{k}:return False
    return True
def discover(p,x,V,b):
    w=Work()
    e=Explain(p,w)
    data=initial(p,x,V,b)
    good={}
    counts=Counter()
    avail={t for t,(path,r,n) in enumerate(p.chunks) if path not in b and t not in p.callers}
    for i,j in sorted(data.items()):
        why=e.prove(j,(avail-{j})|p.callers.keys())
        if not why:continue
        assert j in why
        counts['conflict']+=1
        n=p.chunks[j][2]
        for k in sorted(why&avail,key=lambda t:p.chunks[t][2]):
            cost=p.chunks[k][2]
            if cost>n:break
            v=next((v for v in sorted(scope(p.obs[k])-V) if lifted(p,x,i,k,v,w)),None)
            if not v:continue
            if k!=j:counts['sub']+=1
            if k!=j and cost==n:continue
            pay={l for l in avail-{j} if l==k or p.chunks[l][2]>cost}
            w.charge('screen',len(avail))
            cert=e.prove(j,pay|p.callers.keys())
            if not cert:continue
            assert j in cert and k in cert
            h=cert-p.callers.keys()
            if k!=j:counts['proved']+=1
            good[i]=(j,k,v,h,cert&p.callers.keys())
            if not any(scope(p.obs[t])&V for t in h):counts['disjoint']+=1
            break
    print('result',len(good),dict(counts),dict(w))
    for i,(j,k,v,h,c) in sorted(good.items()):
        print('choice',i,j,k,v,p.chunks[j][2],p.chunks[k][2],sorted(h),sorted(set().union(*(scope(p.obs[t]) for t in h))&V))
    return good
if __name__=='__main__':discover(*params())
