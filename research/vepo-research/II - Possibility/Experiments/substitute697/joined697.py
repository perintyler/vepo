from trim697 import *
def validate(p,x,V,b,choices,U,free=set()):
    w=Work()
    support=set(V)
    reserve=budget(p,choices)
    owner={}
    for i in sorted(U):
        j,k,v,h=choices[i]
        Q=set().union(*(scope(p.obs[t]) for t in h))
        if i in reserve:
            Q=(Q-{1654})|{reserve[i]}
        assert support.isdisjoint(Q) and i in Q and v in Q
        support.update(Q)
        path=p.chunks[k][0]
        assert j in h and k in h and h.isdisjoint(p.callers)
        for t in h:
            y,r,n=p.chunks[t]
            assert y not in b and owner.setdefault(y,path)==path
            assert t==k or n>p.chunks[k][2]
    old,new=block(p,x,choices,U,free)
    assert whole(x,old.keys(),p.base)
    def form(z,f,q):
        return mapped(z,f,tuple(-t for t in q))
    def affected(z,f):
        return {j:form(z,f,q) for j,q in p.obs.items()}
    before=affected(x,old)
    for i in U:
        j,k,v,h=choices[i]
        assert before[j] in [{i},{-i}] and all(not before[t] for t in h-{j})
        fixed={t:r for t,r in p.callers.items() if not before[t]}
        fixed.update({t:p.obs[t] for t in h})
        assert simplify_units(sorted(p.final|signed(fixed,p.active^{j})),w) is None
    assert not before[1338]
    for i,t in reserve.items():
        assert any(j in p.active and -t in q and not before[j] for j,q in p.obs.items())
    assert not any(before[t] for t in p.callers if scope(p.obs[t])&U)
    for c,d,m in p.records:
        y=toggle(x,m)
        assert m<=V and valid(y,p.final)
        assert all(mapped(y,new,q) is None for q in p.final)
        after=affected(y,new)
        change={choices[i][1]:i for i in U}
        for j,r in before.items():
            t=after[j]
            if j in change:
                i=change[j]
                assert (r or t) in [{i},{-i}] and not (r and t)
                assert labels(x,{j:p.obs[j]})==labels(y,{j:p.obs[j]})
            elif j in d:assert not r and not t and r!=t
            else:assert r==t
    print('verify',len(U),len(free),dict(w))

def run():
    p,x,V,b=params()
    opts=trim(p,dict(read()))
    U=fresh(p,x,V,b,opts)
    print('selected',len(U),sorted(U))
    validate(p,x,V,b,opts,U)
    return p,x,V,b,opts,U
if __name__=='__main__':run()
