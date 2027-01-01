from narrow630 import *
def game(o,x,y,W,target,w):
    d,u=x
    e,v=y
    nodes,(base,r)=target
    selected={}
    worst={}
    @cache
    def rec(a,b,n):
        if a==1:
            assert b==1 and n==0
            return 0
        w.charge("game",1,200000)
        i,l,h=d.nodes[a]
        j,s,t=e.nodes[b]
        k,L,H=nodes[n]
        assert i==j<=k
        if j<k:L=H=(0,n)
        values=[]
        for f,(z,(delta,p)) in enumerate([(l,L),(h,H)]):
            if not z:continue
            val,g,q=min((rec(z,q,p)+(W[o[i-1]] if f!=g else 0)-delta,g,q) for g,q in enumerate([s,t]) if q)
            w.charge("arcs",1,2000000)
            selected[a,b,n,f]=g
            values.append((val,f))
        value,worst[a,b,n]=max(values)
        return value
    try:
        score=rec(u,v,r)-base
        a,b,n=u,v,r
        A=B=0
        while a!=1:
            i,l,h=d.nodes[a]
            j,s,t=e.nodes[b]
            k,L,H=nodes[n]
            if j<k:L=H=(0,n)
            def pick():
                for f,(z,(delta,p)) in enumerate([(l,L),(h,H)]):
                    if z:
                        g=selected[a,b,n,f]
                        q=(s,t)[g]
                        yield rec(z,q,p)+(W[o[i-1]] if f!=g else 0)-delta,f,g,z,q,p
            _,f,g,a,b,n=max(pick())
            A|=o[i-1]*f
            B|=o[i-1]*g
        return score,selected,worst,A,B
    finally:rec.cache_clear()

def audit_game(o,x,y,W,target,result,controller):
    d,u=x
    e,v=y
    score,selected,worst,A,B=result
    nodes,(base,r)=target
    w=Work()
    @cache
    def bound(a,b,n):
        if a==1:
            assert b==1 and n==0
            return 0
        w.charge('states',1,200000)
        i=d.nodes[a][0]
        values=[]
        for f in range(2) if controller else [worst[a,b,n]]:
            p=d.nodes[a][f+1]
            if not p:continue
            c,m=nodes[n][f+1] if nodes[n][0]==i else (0,n)
            for g in [selected[a,b,n,f]] if controller else range(2):
                q=e.nodes[b][g+1]
                if not q:
                    assert not controller
                    continue
                w.charge('arcs',1,2000000)
                values.append(bound(p,q,m)-c+(W[o[i-1]] if f!=g else 0))
        assert values
        return (max if controller else min)(values)
    try:
        value=bound(u,v,r)-base
        assert value==score
        return value,dict(w)
    finally:bound.cache_clear()
if __name__=='__main__':
    from proof630 import lift,best
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    target=transform(o,x,y,W,Work())
    w=Work()
    result=game(o,x,y,W,target,w)
    print("game",result[0],dict(w))
    for player in [True,False]:
        print("controller",player,audit_game(o,x,y,W,target,result,player))
    X,Y=result[-2:]
    m,Z=best(o,y,W,X,0,w)
    lift(left,key,X,w)
    lift(right,key,Y,w)
    lift(right,key,Z,w)
    print("optimal",m,sorted(j for j,t in key.items() if t&(X^Z)))
    print("online",sorted(j for j,t in key.items() if t&(X^Y)))
