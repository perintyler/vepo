from persist230 import *

def optimize(g,s,A,k,H,w):
    seq=[]
    layers=[]
    D={(0,False):0}
    seen=0
    for i,r in enumerate(A):
        for b in bits(g.universe^H):
            v=r[b.bit_length()-1]
            if v and abs(v)<=2*k*sum(s): raise ValueError('small gain')
            if v<0 and g.succ[b]: raise ValueError('nonmaximal negative')
        p,q=letter(g,g.universe,H,r)
        seq.append((p,q))
        gain=sum(r[b.bit_length()-1]for b in bits(p))
        N={}
        links={}
        def offer(key,val):
            w.charge('offers',1)
            if key not in N or val>N[key]:
                N[key]=val
                links[key]=(x,first)
        def fee(mask):
            w.charge('bitcost',mask.bit_count())
            return k*changes(s,mask,0)
        for (x,first),v in D.items():
            offer((0,False),v-fee(x))
            free=first or i==0
            y=(x|p)&~q
            offer((y,free),v+gain-fee((x^y)&seen if free else x^y))
        seen|=p|q
        layers.append(links)
        D=N
        w['peak']=max(w['peak'],len(D))
        assert len(D)<=len(s)+2
    key=max(D,key=D.get)
    v=D[key]
    path=[]
    for L in reversed(layers):
        path.append(key[0])
        key=L[key]
    path.reverse()
    j=next((i for i,x in enumerate(path)if not x),len(path))
    x=0
    for p,q in reversed(seq[:j]):x=(x|p)&~q
    for i,(p,q)in enumerate(seq[:j]):
        x=(x|p)&~q
        path[i]=x
    return v,path

def workloads():
    rng=Random(231)
    for t,kind,g,s,T,h,B,w in traces():
        if t not in ('604','513'):continue
        yield t,kind,g,s,T,h,B
        if kind=='single':continue
        n={'604':466,'513':480}[t]
        h=[sum(1<<i for i in rng.sample(range(n),rng.randint(1,6)if j%2 else 1))for j in range(128)]
        yield t,'mixed',g,s,T,h,B
        F=upper(g,T)
        H=next(y for y in bits(F)if (g.succ[y]|y)&F==F)
        S=list(project(g,T,H,F,n,w).values())
        yield t,'sparse',g,s,T,[(S[i%len(S)]&-S[i%len(S)])for i in range(128)],B

def study(t,kind,g,s,T,h,B,k):
    w=Work()
    old,A=linear(g,T,h,w)
    F=upper(g,T)
    neg=union(y for a,b,c,y in T if c and b&~a)
    L=g.universe^union(b|g.succ[b]for b in bits(neg))
    G,S,Q,restore,offset=fix(g,s,A,L,F|L)
    H=next(y for y in bits(G.universe)if G.succ[y]|y==G.universe)
    v,p=optimize(G,S,Q,k,H,w)
    plan=list(map(restore,p))
    a,b=measure(g,s,T,h,plan)
    assert a+k*b==old-v-offset
    menu,_=dp(s,T,h,B,k,w)
    assert menu>=a+k*b
    f1,f2,f3=Flow(),Flow(),Flow()
    x,_=cut(g,s,A,k,f1)
    y,_=cut(G,S,Q,k,f2)
    l,u=signs(g,A)
    R,J,Z,_,o=fix(g,s,A,l,u)
    z,_=cut(R,J,Z,k,f3)
    assert x==v+offset==y+offset==z+o
    print(t,kind,k,a,b,menu-a-k*b,w['prices'],w['peak'],w['offers'],w['bitcost'],w['transitions'],
          f1.arc_visits,f2.arc_visits,f3.arc_visits,len(J),flush=True)
    print('graph',json.dumps([h,plan]))
if __name__=='__main__':
    for args in workloads():
        for k in (1,10):study(*args,k)
