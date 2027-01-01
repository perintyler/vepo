from switch226 import *
from clamp227 import signs
from itinerary import _components
from functools import cache
from fractions import Fraction
Z={0:(0,0)}

def put(D,c,v,p):
    if c not in D or D[c][0]<v:D[c]=(v,p)

def prune(D):
    V={}
    best=None
    for c in sorted(D):
        if best is None or D[c][0]>best:
            V[c]=D[c]
            best=D[c][0]
    return V

def product(X,Y,w):
    w.charge('pairs',len(X)*len(Y))
    D={}
    for a,(v,p)in X.items():
        for b,(u,q)in Y.items():put(D,a+b,v+u,p|q)
    return prune(D)

def packed(s,h,x):
    return sum(x<<(t*len(s))for t in range(h))

def unpack(s,h,x):
    return [(x>>(t*len(s)))&((1<<len(s))-1) for t in range(h)]

def explicit(s,A,I,left,right,w):
    n=len(A)
    d=len(s)
    dist={(x,y):changes(s,x,y)for x in set(I)|{0}for y in I}
    D={0:Z}
    for t in range(left,right+1):
        E={}
        for y in I:
            v=sum(A[t][b.bit_length()-1]for b in bits(y))
            e={}
            for x,M in D.items():
                fee=0 if t==0 else dist[x,y]
                w.charge('steps',len(M))
                for c,(u,p)in M.items():put(e,c+fee,u+v,p|(y<<(t*d)))
            E[y]=prune(e)
        D=E
        assert sum(map(len,D.values()))<=200000
    ans={}
    for x,M in D.items():
        fee=0 if right==n-1 else changes(s,x,0)
        for c,(v,p)in M.items():put(ans,c+fee,v,p)
    return prune(ans)

def frontier(g,s,A,w):
    n=len(A)
    L,U=signs(g,A)
    def count(D):
        w.charge('states',1,200000)
        w.charge('entries',len(D),240000)
        return D
    @cache
    def residual(m):
        if m.bit_count()>12:raise OverflowError
        labels=list(bits(m))
        I=[]
        for y in range(1<<len(labels)):
            w.charge('enum',1)
            x=sum(labels[b.bit_length()-1]for b in bits(y))
            if not any(g.pred[b]&m&~x for b in bits(x)):I.append(x)
            if len(I)>64:raise OverflowError
        return I
    @cache
    def on(m,r,i,j):
        cost=(int(i>0)+int(j<n-1))*s[r.bit_length()-1]
        v=sum(A[t][r.bit_length()-1]for t in range(i,j+1))
        p=packed(s,j-i+1,r)<<(i*len(s))
        return count(product({cost:(v,p)},parts(m^r,i,j),w))
    def parts(m,i,j):
        D=Z
        for h in _components(g,m):D=product(D,solve(h,i,j),w)
        return D
    @cache
    def solve(m,i,j):
        if i>j:return Z
        r=next((b for b in bits(m)if m&(g.succ[b]|b)==m),0)
        if not r:return count(explicit(s,A,residual(m),i,j,w))
        D=solve(m,i+1,j).copy()
        for k in range(i,j+1):
            for c,(v,p)in product(on(m,r,i,k),solve(m,k+2,j),w).items():
                put(D,c,v,p)
        return count(prune(D))
    v=sum(row[b.bit_length()-1]for b in bits(L)for row in A)
    ans=product(parts(U&~L,0,n-1),{0:(v,packed(s,n,L))},w)
    on.cache_clear()
    solve.cache_clear()
    return ans

def supported(D):
    top=[]
    for c,(v,p)in sorted(D.items()):
        while len(top)>=2:
            a,b=top[-2:]
            if (D[b][0]-D[a][0])*(c-b)>=(v-D[b][0])*(b-a):break
            top.pop()
        top.append(c)
    return top

def gaps(D,E):
    return max((v-max(E[a][0]for a in E if a<=c),c)for c,(v,p)in D.items())

def job(t,kind,g,s,T,h,B,w):
    w=Work()
    old,A=linear(g,T,h,w)
    D=frontier(g,s,A,w)
    M=Work()
    E=explicit(s,A,B,0,len(h)-1,M)
    for table in (D,E):
        for c,(v,p)in table.items():
            assert measure(g,s,T,h,unpack(s,len(h),p))==(old-v,c)
            assert max(D[j][0]for j in D if j<=c)>=v
    S=supported(D)
    f=Flow()
    for a,b in zip(S,S[1:]):
        k=Fraction(D[b][0]-D[a][0],b-a)
        v,p=cut(g,s,A,k.numerator,f,k.denominator)
        assert v==D[a][0]*k.denominator-a*k.numerator
    for k in [0,old+1]:
        v,p=cut(g,s,A,k,f)
        assert v==max(u-c*k for c,(u,_)in D.items())
    assert old-D[max(D)][0]==sum(min(bill(T,m,x)for x in B)for m in h)
    endpoint=min(sum(bill(T,m,x)for m in h)for x in [0,g.universe])
    print(t,kind,len(D),len(S),len(E),gaps(D,{a:D[a]for a in S}),gaps(D,E),old-D[0][0],old-D[max(D)][0],endpoint,dict(w),M['steps'],f.arc_visits,flush=True)
    print('graph',t,kind,json.dumps([old,D,S,E]))
if __name__=='__main__':
    for args in traces():job(*args)
