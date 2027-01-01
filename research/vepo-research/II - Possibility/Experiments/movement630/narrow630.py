from move630 import *
def transform(o,x,y,W,w):
    src,start=x
    d,u=y
    nodes=[(len(o)+1,None,None)]
    span=[0]
    intern={}
    def make(i,L,H):
        if L==H:return L
        k=min(L[0],H[0])
        a,b=L[0]-k,L[1]
        c,f=H[0]-k,H[1]
        key=i,(a,b),(c,f)
        if key not in intern:
            w.charge('nodes',1,149999)
            intern[key]=len(nodes)
            nodes.append(key)
            span.append(max(a+span[b],c+span[f]))
        return (k,intern[key])
    def choose(X,Y):
        (a,x),(b,y)=sorted((X,Y))
        if x==y or a+span[x]<=b:return a,x
        c,t=merge(x,b-a,y)
        return a+c,t
    @cache
    def merge(x,gap,y):
        w.charge('apply',1,400000)
        i,l,h=nodes[x]
        j,s,t=nodes[y]
        if i<j:s=t=(0,y)
        if j<i:l=h=(0,x)
        return make(min(i,j),choose(l,(gap+s[0],s[1])),choose(h,(gap+t[0],t[1])))
    @cache
    def visit(p,q):
        if q==1:
            assert p==1
            return (0,0)
        w.charge('cofactor',1,200000)
        i,l,h=d.nodes[q]
        j,s,t=src.nodes[p]
        assert i==j
        def arm(flag,a):
            choices=[]
            for take,z in enumerate([l,h]):
                if z:
                    c,n=visit(a,z)
                    choices.append((c+(W[o[i-1]] if flag!=take else 0),n))
            return choices[0] if len(choices)==1 else choose(*choices)
        if not s:return arm(1,t)
        if not t:return arm(0,s)
        return make(i,arm(0,s),arm(1,t))
    try:return nodes,visit(start,u)
    finally:
        merge.cache_clear()
        visit.cache_clear()
def compare(o,x,diagram,w):
    d,u=x
    nodes,(base,r)=diagram
    def arcs(a,b):
        i,l,h=d.nodes[a]
        j,s,t=nodes[b]
        assert i<=j
        if i<j:s=t=(0,b)
        if l:yield 0,l,*s
        if h:yield o[i-1],h,*t
    @cache
    def count(a,b):
        if a==1:
            assert not b
            return Counter({0:1})
        w.charge("states",1,200000)
        c=Counter()
        for flag,z,price,n in arcs(a,b):
            for k,v in count(z,n).items():c[k+price]+=v
        w.charge("hist",len(c),2000000)
        return c
    def get(dist,index):
        dist-=base
        assert 0<=index<count(u,r)[dist]
        X=0
        a,b=u,r
        while a!=1:
            for flag,z,price,n in arcs(a,b):
                m=count(z,n)[dist-price]
                if index<m:
                    X|=flag
                    dist-=price
                    a,b=z,n
                    break
                index-=m
            else:raise AssertionError
        return X
    return Counter({k+base:v for k,v in count(u,r).items()}),get,count.cache_clear
def backward(o,x,y,W):
    w=Work()
    try:
        target=transform(o,x,y,W,w)
        print('built',dict(w))
        a,get,clear=compare(o,x,target,w)
        print('hist',sum(a.values()),sorted(a.items()))
        clear()
    except OverflowError as exc:print("limit",exc)
    finally:print(dict(w))
if __name__=="__main__":
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    backward(o,x,y,W)
    backward(o,y,x,W)
