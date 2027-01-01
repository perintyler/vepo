from selector490 import *
from collections import defaultdict

def scores(cache,W,A):
    names,data0,fixed,C,ts=lazydata(cache,W)
    P=[]
    for n,t in ts.items():
        M=make(t,C,W)
        P.extend(polynomial(M.roots[j],W) for j in select(M,A))
    return P

def shift(P,b,L):
    out=[]
    for row in P:
        L.charge('transform',len(row))
        r=row.copy()
        for m,v in row.items():
            if m&b:
                r[m]=-v
                k=m^b
                r[k]=r.get(k,0)+v
                if not r[k]:del r[k]
        out.append(r)
    return out
def convert(P,a,L):
    for b in bits(a):P=shift(P,b,L)
    return P

def measure(P,L):
    terms=Counter()
    for r in P:
        L.charge('measure',len(r))
        terms.update(m for m,v in r.items() if m and v)
    s=sum(m.bit_count() for m in terms)
    return 3*len(terms)+2*s+4*sum(terms.values()),len(terms),s,sum(terms.values())

def descend(P,a,L):
    Q=convert(P,a,L)
    s=measure(Q,L)
    scope=reduce(or_,(m for r in P for m in r),0)
    for it in range(6):
        old=a
        for b in bits(scope):
            R=shift(Q,b,L)
            v=measure(R,L)
            if v[0]<s[0]:Q,a,s=R,a^b,v
        if old==a:break
    assert convert(P,a,L)==Q
    return a,s,it+1

def discover(P,L):
    F=defaultdict(list)
    for i,row in enumerate(P):
        for t,v in row.items():
            if not v:continue
            L.charge('subsets',(1<<t.bit_count())-1,2000000)
            for m in subsets(t):
                if m:F[m].append((i,t^m,v))
    L.charge('supports',len(F),400000)
    return F

def fee(m,row,x):
    v=Counter()
    for i,k,w in row:
        if k&x==k:v[i]+=w
    n=sum(bool(z) for z in v.values())
    return 0 if not n else 3+2*m.bit_count()+4*n

def factors(F,L,detail=False):
    masks={m:reduce(or_,(k for i,k,v in r),0) for m,r in F.items()}
    if detail:print('scopes',sorted(Counter(s.bit_count() for s in masks.values()).items()),sum(1<<s.bit_count() for s in masks.values()),flush=True)
    G={}
    for m,r in F.items():
        s=masks[m]
        L.charge("rows",1<<s.bit_count(),400000)
        L.charge("pricing",len(r)<<s.bit_count())
        v={x:fee(m,r,x) for x in subsets(s)}
        for k in bits(s):
            L.charge("cofactor",len(v)//2)
            if all(v[x]==v[x|k] for x in subsets(s^k)):
                s^=k
                v={x:v[x] for x in subsets(s)}
        if s not in G:G[s]=v
        else:
            for x,y in v.items():G[s][x]+=y
    return G

def solve(G,L):
    history=[]
    while pool:=reduce(or_,G,0):
        def bag(k):return reduce(or_,(m for m in G if m&k),0)
        L.charge('order',pool.bit_count()*len(G))
        b=min(bits(pool),key=lambda k:bag(k).bit_count())
        s=bag(b)^b
        H={m:G.pop(m) for m in list(G) if m&b}
        L['bits']=max(L['bits'],s.bit_count()+1)
        L.charge('rows',1<<s.bit_count(),400000)
        L.charge('pairs',len(H)<<(s.bit_count()+1))
        choice=set()
        accum=G.setdefault(s,Counter())
        for x in subsets(s):
            u=sum(r[x&m] for m,r in H.items())
            v=sum(r[(x|b)&m] for m,r in H.items())
            if v<u:choice.add(x)
            accum[x]=accum.get(x,0)+min(u,v)
        history.append((s,b,choice))
    a=0
    for s,b,choice in reversed(history):
        if a&s in choice:a|=b
    return G.get(0,{0:0})[0],a

def main():
    W,A,L=Work(),Work(),Work()
    P=scores(sys.argv[1],W,A)
    scope=reduce(or_,(m for r in P for m in r),0)
    print('scores',len(P),scope.bit_count(),dict(W),dict(A))
    try:
        for a in (0,scope):
            print('start',a,measure(convert(P,a,L),L),flush=True)
            print('descent',descend(P,a,L),flush=True)
        F=discover(P,L)
        G=factors(F,L,True)
        value,a=solve(G,L)
        assert measure(convert(P,a,L),L)[0]==value
        print('exact',value,a)
    except OverflowError as e:print("cap",str(e))
    finally:print(dict(L))
if __name__=='__main__':main()
