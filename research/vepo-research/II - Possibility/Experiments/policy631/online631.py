from narrow630 import *
def game(o,x,y,W,target,w):
    d,u=x
    e,v=y
    nodes,(base,r)=target
    selected={}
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
            values.append(val)
        return max(values)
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
        return score,selected,A,B
    finally:rec.cache_clear()
def run(o,x,y,W):
    from proof630 import best
    w=Work()
    target=transform(o,x,y,W,w)
    print("offline",dict(w))
    w=Work()
    try:
        score,selected,A,B=game(o,x,y,W,target,w)
        dist,C=best(o,y,W,A,0,w)
        cost=sum(W[t] for t in bits(A^B))
        print("game",score,len(selected),A,B,C,cost,dist)
        assert cost-dist==score
    except OverflowError as exc:print("limit",exc)
    finally:print(dict(w))
if __name__=="__main__":
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    run(o,x,y,W)
