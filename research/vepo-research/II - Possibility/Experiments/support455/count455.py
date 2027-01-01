from support455 import *
from select449 import branch
from collections import Counter

def interval(q):
    a=b=q.get(0,0)
    for m,v in q.items():
        if m:
            if v<0:a+=v
            else:b+=v
    return a,b

def visit(m,F,G,T,L,out):
    L.charge("nodes",1,200000)
    L.charge("inspect",sum(len(q)+1 for z in (F,G,T) for q in z.values()))
    constraints={}
    for j,q in F.items():
        a,b=interval(q)
        if b<0:return
        if a<0:constraints[j]=q
    tail={}
    gaps={}
    lower=0
    for j,q in G.items():
        a,b=interval(q)
        x,y=interval(T[j])
        if min(y,b)<=0:continue
        if x<=0:tail[j]=T[j]
        lower=max(lower,a)
        gaps[j]=q
    if not gaps:return
    gaps={j:q for j,q in gaps.items() if interval(q)[1]>=lower}
    votes=Counter()
    for z in ([tail] if tail else [constraints,gaps]):
        for q in z.values():
            for u,v in q.items():
                for b in bits(u):votes[b]+=abs(v)
    if not votes:
        assert not constraints and lower>0
        out[lower]+=1<<m.bit_count()
        return
    b=max(votes,key=votes.get)
    for on in [False,True]:
        visit(m^b,*(branch(z,b,on) for z in [constraints,gaps,{j:T[j] for j in gaps}]),L,out)

def count(t,R,L):
    P,O,H=live(t,R,L)
    out=Counter()
    for i,h in H.items():
        if h==P[i]:continue
        f={j:subtract(p,P[i]) for j,p in P.items() if j!=i}
        g={j:subtract(h,o) for j,o in O.items()}
        v={j:subtract(subtract(h,P[i]),subtract(o,P[j])) for j,o in O.items() if j in P}
        for j in O:
            if j not in P:v[j]=subtract(h,P[i])
        for z in (f,v):
            for j,q in z.items():q[0]=q.get(0,0)-int(i>j)
        visit(t.optional,f,g,v,L,out)
    out[0]=(1<<t.optional.bit_count())-sum(out.values())
    assert out[0]>=0
    return out

def show(t,R,L):
    h=count(t,R,L)
    print(t.n,sorted(h.items()),L["nodes"],L["inspect"],flush=True)
    return max(h)
if __name__=="__main__":solve(show)
