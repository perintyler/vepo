from closure855 import closure,Budget,records,json,Path,labels,signed,valid,toggle,Infeasible
from repair_rules import toggled
E=Path(__file__).parent

def certify(V,H,obs,left,right,w):
    a,b=[set(H)|signed(obs,s) for s in (left,right)]
    l,r=[closure(c,V,w)[2] for c in (a,b)]
    change=set(map(abs,l&{-t for t in r}))
    single=len(V-set(map(abs,l|r)))
    same=a|{toggled(c,change) for c in b}
    out=dict(left=len(l),right=len(r),neither=single,bound=len(change),
             dormant=sorted(obs.keys()-left-right),labels=len(obs))
    try:rows,G,f,m=closure(same,V,w)
    except Infeasible:
        return dict(out,conflict=True),None
    out.update(fixed=len(f),remaining=len(G))
    if G:return out,None
    assert set(map(abs,f))==V
    A={i:i in f for i in V}
    C=toggle(A,change)
    assert valid(A,a) and valid(C,b)
    assert labels(A,obs)==left and labels(C,obs)==right
    return out,(A,C)

if __name__=='__main__':
    proof={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'increment865/main.log').read_text().splitlines())}
    for key,tag,x,y,obs,H,d,A,L,C in records():
        w=Budget()
        left,right=labels(x,obs),labels(y,obs)
        z,pair=certify(set(x),H,obs,left,right,w)
        assert z['bound']<=d
        if pair is not None:assert pair==(A,C) and d==z['bound']
        r=proof[key,tag]
        cur,prior=A,left
        total=0
        for step in r['path']:
            w.charge('verify',len(A)+sum(len(c)+1 for c in H)+sum(len(q) for q in obs.values()))
            cur=toggle(cur,step)
            assert valid(cur,H)
            nxt=labels(cur,obs)
            total+=len(prior^nxt)
            prior=nxt
        assert cur==C and sum(map(len,r['path']))==d
        if not z['dormant']:assert total==len(left^right)
        print(json.dumps(dict(z,key=key,tag=tag,unique=pair is not None,work=w,V=len(x),observed=total,
                              necessary=len(left^right)),sort_keys=True))
