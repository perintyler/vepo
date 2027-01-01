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
                    if not q or ((subset==1 and flag<bit) or (subset==2 and flag>bit)):continue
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

from narrow630 import compare,transform
from probe629 import verify
from hashlib import sha256
def best(o,y,W,X,mode,w):
    d,v=y
    @cache
    def rec(q):
        if q==1:return 0,0
        w.charge('scalar',1)
        i,l,h=d.nodes[q]
        b=o[i-1]
        flag=int(bool(X&b))
        choices=[]
        for t,k in enumerate([l,h]):
            if not k or mode==1 and t>flag or mode==2 and t<flag:continue
            res=rec(k)
            if res!=None:choices.append((res[0]+W[b]*(flag!=t),res[1]|(b*t)))
        return min(choices,default=None)
    try:return rec(v)
    finally:rec.cache_clear()
def profile(o,x,y,W,mode,w):
    if mode:return move(o,x,y,W,w,mode)
    return compare(o,x,transform(o,x,y,W,w),w)
def lift(z,key,X,w):
    M=union(z.label[j] for j,t in key.items() if X&t)
    assert all(bool(X&t)==bool(M&z.label[j]) for j,t in key.items())
    verify(z.F,z.U,M)
    return z.witness(M,w)
def test(a,b,key,W,o,x,y,mode):
    w=Work()
    H,get,clear=profile(o,x,y,W,mode,w)
    print('stats',mode,len(H),sum(H.values()),H[0],H[-1],max(H),H[max(H)],sum(k*v for k,v in H.items() if k>=0)/(sum(H.values())-H[-1]))
    if mode==2:print('reverse',sorted(H.items()))
    assert H[0]==36811649297940480
    for length,n in sorted(H.items()):
        for idx in sorted({0,n-1}):
            X=get(length,idx)
            A=lift(a,key,X,w)
            w['source']+=1
            result=best(o,y,W,X,mode,w)
            if length<0:
                assert result==None
                continue
            dist,Y=result
            assert length==dist==sum(W[t] for t in bits(X^Y))
            B=lift(b,key,Y,w)
            w['target']+=1
            if length==max(H) and idx==0:
                print("worst",mode,dist,len(A^B),sha256(repr([sorted(A),sorted(B)]).encode()).hexdigest(),sorted(j for j,t in key.items() if t&X and not t&Y),sorted(j for j,t in key.items() if t&Y and not t&X))
    print(dict(w))
    clear()
if __name__=="__main__":
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    for mode in (1,0):test(left,right,key,W,o,x,y,mode)
    for mode in (2,0):test(right,left,key,W,o,y,x,mode)
