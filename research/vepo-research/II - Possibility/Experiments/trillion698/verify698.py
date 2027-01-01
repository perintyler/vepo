from joined697 import *
from gate696 import A,P,L,H,check,subsets
def join():
    p,doc=instance()
    x=p.witness(p.anchor)
    S=set(doc['retained'])
    V=set(doc['coordinates'])
    b={p.chunks[j][0] for j in S}
    options=trim(p,dict(read()))
    U=fresh(p,x,V,b,options)-A
    assert len(U)==34
    check(p,doc,x)
    Z={j for j,r in p.obs.items() if scope(r) and scope(r)<=L-P and p.chunks[j][0] not in b}
    paths={p.chunks[j][0] for j in Z}
    assert not V&L and P<=L and A<=L
    assert all(scope(p.obs[j])<=V for j in S)
    assert all(m<=V for c,d,m in p.records)
    assert not any(scope(r)&(A|P) for r in p.callers.values())
    for i in U:
        j,k,v,h=options[i]
        assert not any(scope(p.obs[t])&L for t in h)
    validate(p,x,V|L,b|paths,options,U)
    return p,x,doc,U,options,Z
def verify(p,x,doc,U,opts,Z,T=set()):
    S=set(doc['retained'])
    old,new=block(p,x,opts,U,T)
    w=Work()
    inp=set(old)|A|P
    assert whole(x,inp,p.base)
    affected={i+39 for i in A|P}
    ids={opts[i][0] for i in U}
    extra={opts[i][1] for i in U}
    providers={opts[i][0] for i in U if opts[i][0]!=opts[i][1]}
    assert len(ids)==len(extra)==len(U)
    assert not affected&(ids|extra|p.paid)
    varying={j for j,r in p.obs.items() if truth(x,inp,r)}
    if not T:assert varying==ids|affected
    assert not S&varying and not Z&varying-{i+39 for i in A}
    for i in U:
        assert {abs(t) for t in truth(x,inp,p.obs[opts[i][0]])}=={i}
    for i in A|P:assert {abs(t) for t in truth(x,inp,p.obs[i+39])}=={i}
    for subset in subsets(A):
        for off in [False,True]:
            delta={i+39 for i in subset}|({331,343} if off else set())
            assert delta<=Z
            mask=H if off else subset
            inputs=old|{i:i for i in P}
            outputs=new|{i:i for i in P}
            z=toggle(x,subset)
            for c,d,m in p.records:
                y=toggle(z,m|mask)
                w.charge('hard',sum(map(len,p.final)))
                assert all(mapped(y,outputs,r) is None for r in p.final)
                for j,q in p.obs.items():
                    w.charge('obs',len(q))
                    r=tuple(-t for t in q)
                    a=mapped(z,inputs,r)
                    b=mapped(y,outputs,r)
                    if j in d|delta:
                        assert not a and not b and a!=b and j not in p.callers
                    elif off and j-39 in P:
                        assert a=={-(j-39)} and b is None
                    elif j in extra:
                        i,=[t for t in U if opts[t][1]==j]
                        assert (a or b) in [{i},{-i}] and not (a and b)
                        assert all(holds(z,t) for t in q)==all(holds(y,t) for t in q)
                    else:assert a==b
    print('verify',len(inp),len(varying),len(providers),dict(w))
if __name__=='__main__':verify(*join())
