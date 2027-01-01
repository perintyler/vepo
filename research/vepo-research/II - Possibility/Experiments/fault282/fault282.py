from cuts281 import *
from fractions import Fraction
def minimal(rows,p,w):
    out=[]
    for x in sorted(set(rows),key=lambda m:(m.bit_count(),m)):
        if x.bit_count()>p:break
        w.charge('subs',len(out)+1)
        if not any(not y&~x for y in out):
            w.charge('admit',1,250000)
            out.append(x)
    return tuple(out)

def failed(V,E,h,p,w):
    pred={x:[]for x in V}
    for (a,b),m in E.items():pred[b].append((a,m))
    R={x:(0,)if x!=h else()for x in V}
    for step in range(len(V)):
        before=R.copy()
        for b in sorted(V):
            if b==h or not R[b]:continue
            guards=[]
            for a,m in pred[b]:
                g=R[a]
                if m and m.bit_count()<=p:g=minimal(g+(m,),p,w)
                if g!=(0,):guards.append(g)
            z=(0,)
            for g in sorted(guards,key=lambda a:(len(a),-min((b.bit_count()for b in a),default=0))):
                if not z:break
                w.charge("cross",len(z)*len(g),40000000)
                if len(z)*len(g)>400000:raise OverflowError('single-product')
                z=minimal((x|y for x in z for y in g),p,w)
            R[b]=z
        if before==R:
            w.charge('rounds',step+1)
            return R
    raise AssertionError

def masks(E):
    T={}
    i=0
    for e,c in sorted(E.items()):
        T[e]=((1<<c)-1)<<i
        i+=c
    return T

def losses(V,T,h,p,w):
    L=failed(V,T,h,p,w)
    R=failed(V,{(b,a):m for (a,b),m in T.items()},h,p,w)
    return {i:minimal(L[i]+R[i],p,w)for i in V}

def profile282(S,p):
    score=Counter()
    for row in S.values():
        t=defaultdict(int)
        for m in row:
            for i in labels(m):t[i]=max(t[i],Fraction(1,m.bit_count()))
        score.update(t)
    return sum(v for i,v in score.most_common(p))
def protected(V,E,w):
    return {e:cut(V,E,*e,11,w)[0]for e in E}
if __name__=='__main__':
    V,E=real()
    w=Work()
    B=protected(V,E,w)
    print("maxflow",w)
    for p in [3,6,10]:
        w=Work()
        try:
            S=losses(V,{e:m if B[e]<=p else 0 for e,m in masks(E).items()},141,p,w)
            X={m for row in S.values()for m in row}
            costs=Counter(m.bit_count()for m in X)
            print("guards",p,sum(map(bool,S.values())),len(X),sum(map(len,S.values())),union(X).bit_count(),profile282(S,p),costs,w,flush=True)
        except OverflowError as e:print('stop',p,e,w,flush=True)
