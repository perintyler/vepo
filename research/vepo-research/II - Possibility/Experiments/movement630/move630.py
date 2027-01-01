from joint630 import *
def move(o,x,y,W,w,subset):
    d,u=x
    e,v=y
    @cache
    def rec(i,a,R):
        if i==len(o):
            assert a==1 and R in [(),((1,0),)]
            return Counter({0 if R else -1:1})
        w.charge("states",1,200000)
        w.charge("cells",len(R),2000000)
        counts=Counter()
        for flag,z,P,offset in arcs(i,a,R):
            for dist,n in rec(i+1,z,P).items():
                counts[dist+offset if dist>=0 else -1]+=n
        w.charge("hist",len(counts),2000000)
        return counts
    def arcs(i,a,R):
        k,l,h=d.nodes[a]
        assert k==i+1
        for flag,z in enumerate([l,h]):
            if not z:continue
            costs={}
            for b,c in R:
                j,s,t=e.nodes[b]
                assert k==j
                for bit,q in enumerate([s,t]):
                    if not q or (subset and flag<bit):continue
                    w.charge('relax',1)
                    cost=c+(W[o[i]] if bit!=flag else 0)
                    if q not in costs or cost<costs[q]:costs[q]=cost
            offset=min(costs.values(),default=0)
            P=tuple(sorted((q,c-offset) for q,c in costs.items()))
            w['width']=max(w['width'],len(P))
            yield flag,z,P,offset
    R0=((v,0),)
    def get(dist,n):
        a,R=u,R0
        X=0
        assert 0<=n<rec(0,u,R0)[dist]
        for i,t in enumerate(o):
            for flag,z,P,k in arcs(i,a,R):
                if 0<=dist<k:continue
                j=dist-k if dist!=-1 else -1
                count=rec(i+1,z,P)[j]
                if n<count:
                    if flag:X|=t
                    a,R,dist=z,P,j
                    break
                n-=count
            else:raise AssertionError
        return X
    try:return rec(0,u,R0),get,rec.cache_clear
    except BaseException:
        rec.cache_clear()
        raise
def run(o,x,y,W,subset):
    w=Work()
    try:
        a,get,clear=move(o,x,y,W,w,subset)
        print('hist',subset,sum(a.values()),sorted(a.items()))
        clear()
    except OverflowError as exc:print('limit',subset,str(exc))
    finally:print(dict(w))
if __name__=="__main__":
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    for sub in (True,False):run(o,x,y,W,sub)
