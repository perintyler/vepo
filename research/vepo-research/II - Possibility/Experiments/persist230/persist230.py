from uniform229 import *
from collections import deque,Counter

def letter(g,F,H,r):
    positive=union((b|g.pred[b])&F for b in bits(F^H)if r[b.bit_length()-1]>0)|H
    negative=sum(b for b in bits(F^H)if r[b.bit_length()-1]<0)
    assert not positive&negative
    return positive,negative

def orbit(moves,w,tag):
    results={0:()}
    todo=deque([0])
    while todo:
        x=todo.popleft()
        w.charge(tag,len(moves))
        for (p,q),m in moves.items():
            y=(x|p)&~q
            if y not in results:
                results[y]=results[x]+(m,)
                todo.append(y)
                if len(results)>60000:raise OverflowError
    return results

def prepare513():
    t,n,g,R,C=next(z for z in fixtures()if z[0]=='513')
    w=Work()
    s=sizes[t]
    T=[r[:4]for r in R]
    F=upper(g,T)
    H=next(y for y in bits(F)if (g.succ[y]|y)&F==F)
    neg=union(y for a,b,c,y in T if c and b&~a)
    L=g.universe^union(b|g.succ[b]for b in bits(neg))
    _,A=linear(g,T,[1<<i for i in range(n)],w)
    f=Flow()
    a=anchor(g,s,A,L,F|L,f)
    S=project(g,T,H,F,n,w)
    Z=unions(S,w)
    return g,s,T,F,H,a,S,Z,w,f

def make(g,s,T,F,H,S,Z,w):
    allmoves={}
    strong={}
    for q,m in Z.items():
        _,[r]=linear(g,T,[m],w)
        for y in bits(F^H):
            v=r[y.bit_length()-1]
            assert not v or abs(v)>2*sum(s)
            if v<0:assert not g.succ[y]&F
        k=letter(g,F,H,r)
        allmoves.setdefault(k,m)
        if k not in strong:
            w.charge('extend',len(S))
            z=union(p for j,p in S.items()if not j&~q)
            for b in dict.fromkeys([m,z]):
                _,[r]=linear(g,T,[b],w)
                assert letter(g,F,H,r)==k
                if sum(r[i.bit_length()-1]for i in bits(k[0]))>2*sum(s):
                    strong[k]=b
                    break
    return allmoves,strong

def job():
    g,s,T,F,H,a,S,Z,w,f=prepare513()
    M,B=make(g,s,T,F,H,S,Z,w)
    print('alphabet',len(Z),len(M),len(B),dict(w),flush=True)
    up=orbit(M,w,'upper')
    low=orbit(B,w,'lower')
    print('sizes',len(up),len(low),Counter(map(len,up.values())),Counter(map(len,low.values())),dict(w),flush=True)
    assert low.keys()<=up.keys()
    for x in Random(230).sample(sorted(low),min(400,len(low))):
        h=[a,*low[x]]
        old,A=linear(g,T,h,w)
        d=len(s)+1
        K=[[d*v for v in row]for row in A]
        for y in bits(F):K[-1][y.bit_length()-1]+=(-1 if y&x else 1)
        v,p=cut(g,s,K,d,f)
        u,b=measure(g,s,T,h,p)
        assert v==d*(old-u-b)+((x^p[-1])&F).bit_count()-x.bit_count()
        assert p[-1]&F==x
    print('sample',f,dict(w))
    print('graph',json.dumps([F,H,a,low,sorted(up.keys()-low.keys()),[(k,m)for k,m in M.items()if k not in B]]))

if __name__=='__main__':job()
