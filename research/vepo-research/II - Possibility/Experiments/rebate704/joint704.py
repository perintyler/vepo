from move703 import *
from archive704 import Archive,evaluate
def trial(a,opt,sel,ans,w):
    reserve=set().union(*(scope(a.obs[k]) for k in sel.values()))
    ids=sorted(set(a.obs)-set(sel.values()))
    low=Archive(a.x,a.B,a.F,a.D,[a.K[j] for j in ids],reserve,opt)
    lower={(c,frozenset(ids[i] for i in d)) for c,d in low.effects()}
    merge(w,low.work)
    base=Archive(a.x,a.B,a.F,a.D,a.K,set(),opt)
    big=base.effects()
    merge(w,base.work)
    if lower!=big.keys():return 'gap',len(big),len(lower)
    assert evaluate(big,0,w)==ans.keys()
    free=set(sel)
    assert whole(a.x,free,a.B)
    assert all(not truth(a.x,free,q) for q in a.D.values())
    F,_=simplify_units(sorted(a.F|signed(a.D,labels(a.x,a.D))),w)
    used=set()
    assert {j for j,q in a.obs.items() if truth(a.x,free,q)}==set(sel.values())
    for i,j in sel.items():
        q=a.obs[j]
        assert truth(a.x,free,q) in [{i},{-i}]
        assert (set(q)<=(F|{TRUE}) if j in a.input else any(-t in F for t in q))
        assert not scope(q)&used
        used.update(scope(q))
    for (c,d),(u,y) in big.items():
        w.charge('lift',sum(map(len,a.B))+4*len(a.K)+len(a.x))
        if not whole(u,free,a.B) or any(truth(u,free,q)!=truth(a.x,free,q) for q in a.obs.values()):return 'old',len(big)
        if any(u[i]!=a.x[i] or u[i]!=y[i] for i in free):return 'bit',len(big)
        assert not d&set(sel.values())
    direct=Work()
    keys=sorted(free)
    for subset in [keys,keys[::2],keys[1::2],keys[:1]]:
        g=set(subset)
        change={sel[i] for i in g}
        paths={a.K[j][0] for j in change}
        cost=(len(paths),sum(a.K[j][2] for j in change),len(g))
        result={(add(c,cost),frozenset(d|change)) for c,d in evaluate(big,sum(base.bits[p] for p in paths),w)}
        check=ImageFront(toggle(a.x,g),a.B,a.F,a.D,a.K)
        assert check.effects().keys()==result
        merge(direct,check.work)
        if len(big)>len(ans):print('reversal',subset,sorted(c for c,d in result))
    return 'ok',len(big),len(ans),dict(direct)
if __name__=='__main__':
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():
        a=Pair(x,B,B|T,D,ks[p])
        ans=candidates(a)
        w=Work()
        chosen,c=discover(a,ans,w)
        if not chosen:continue
        opt={a.K[t][0] for t in chosen.values()}
        print("case",json.dumps([p,j,len(chosen),len(opt),trial(a,opt,chosen,ans,w),dict(w)]))
