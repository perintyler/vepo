from universal228 import *

def project(g,T,H,F,n,w):
    cols=sorted({m for a,b,c,y in T if y&F and y!=H and c and a!=b for m in (a,b)if m})
    S={}
    w.charge('patterns',n*len(cols))
    for i in range(n):
        q=sum(1<<j for j,m in enumerate(cols)if m>>i&1)
        S[q]=S.get(q,0)|(1<<i)
    return S

def unions(S,w):
    R={0:0}
    for q,b in S.items():
        w.charge('unions',len(R))
        for p in list(R):
            R.setdefault(p|q,R[p]|(b&-b))
            if len(R)>120000:raise OverflowError
    return R

def anchor(g,s,A,L,U,f):
    G,S,Q,lift,c=fix(g,s,A,L,U)
    for i,r in enumerate(Q):
        z=[(v+k)*(len(S)+1)+1 for v,k in zip(r,S)]
        _,p=cut(G,S,[z],0,f)
        if not p[0]:return 1<<i
    raise ValueError

def leaves(g,s,F,H,r):
    x=H
    for y in bits(F^H):
        if r[y.bit_length()-1]>0:
            assert r[y.bit_length()-1]>sum(s)
            x|=y|(g.pred[y]&F)
    return x

def forced(g,s,F,H,r,x):
    if any(r[b.bit_length()-1]<0 for b in bits(x^H)):return False
    return sum(r[b.bit_length()-1]-s[b.bit_length()-1]for b in bits(x))>0

def job(t,n,g,R,C):
    w=Work()
    f=Flow()
    s=sizes[t]
    T=[r[:4]for r in R]
    F=upper(g,T)
    H=next(y for y in bits(F)if (g.succ[y]|y)&F==F)
    neg=union(y for a,b,c,y in T if c and b&~a)
    L=g.universe^union(b|g.succ[b]for b in bits(neg))
    _,A=linear(g,T,[1<<i for i in range(n)],w)
    a=anchor(g,s,A,L,F|L,f)
    S=project(g,T,H,F,n,w)
    Z=unions(S,w)
    M={0:0}
    def add(m,r):
        x=leaves(g,s,F,H,r)
        if forced(g,s,F,H,r,x):M.setdefault(x,m)
        return x
    for i,r in enumerate(A):add(1<<i,r)
    single=len(M)
    possible={}
    for q,m in Z.items():
        _,[r]=linear(g,T,[m],w)
        x=add(m,r)
        possible[x]=x
        if x not in M:
            w.charge('extensions',len(S))
            z=union(p for k,p in S.items()if not k&~q)
            _,[r]=linear(g,T,[z],w)
            assert x==add(z,r)
    up=None
    if t=='604':
        assert not neg&(F^H)
        up=set(unions(possible,w))|{0}
        assert M.keys()<=up
    print(t,hex(F),hex(H),a.bit_length()-1,len(S),len(Z),len(possible),single,len(M),len(up)if up else '-',dict(w),flush=True)
    print('graph',t,json.dumps([F,H,a,M,sorted(up-M.keys())if up else []]))
    for x,m in list(M.items())[::max(1,len(M)//200)]:
        old,Q=linear(g,T,[a,m],w)
        c,p=cut(g,s,Q,1,f)
        u,b=measure(g,s,T,[a,m],p)
        assert old-c==u+b and p[0]&F==0 and p[1]&F==x
        Q2=[[(len(s)+1)*v+int(bool(x>>i&1))*-1+int(not (x>>i&1)) if F>>i&1 and j else
             (len(s)+1)*v for i,v in enumerate(row)]for j,row in enumerate(Q)]
        v,q=cut(g,s,Q2,len(s)+1,f)
        assert q[1]&F==x
    print('checks',t,f,dict(w))

if __name__=='__main__':
    for a in fixtures():
        if a[0] in ('604','513'):job(*a)
