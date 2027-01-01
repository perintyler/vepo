from repair638 import *
from proof636 import model
from preference_cores import simplify_units
from collections import Counter
from itertools import combinations

def changes(C,D,c,P,w):
    w.charge('rows',len(C)+len(D))
    z={abs(t):t>0 for t in P}
    assert len(z)==len(P) and set(c)&set(P)
    cond=tuple(-l for l in c)
    for row in C:
        if any(t in P for t in row):continue
        if any(-t in P for t in row):
            yield cond+tuple(-l for l in row if abs(l) not in z)
    for pair in D.values():
        inside=[t for t in pair if abs(t) in z]
        if not inside:continue
        if all(t in P for t in inside):
            # Newly active after the update despite a currently false factor.
            for t in inside:
                yield cond+(-t,)+tuple(l for l in pair if abs(l) not in z)
        else:
            # Any previously active instance would be lost.
            yield cond+tuple(pair)

def safe(C,D,c,P,w):
    tests=list(changes(C,D,c,P,w))
    w.charge('cells',sum(map(len,tests)),2000000)
    return all(refuted(C,tests,w))
def search(C,D,G,w):
    degree=Counter(t for c in G for t in c)
    plans=[]
    R=C.copy()
    for c in G:
        chosen=None
        if refuted(R,[tuple(-t for t in c)],w)[0]:
            chosen=()
        else:
            pivots=sorted(c,key=lambda t:(-degree[t],abs(t)))
            for t in pivots:
                if safe(R,D,c,(t,),w):
                    chosen=t,
                    break
            if not chosen:
                for t in pivots:
                    near=Counter(l for r in R if -t in r for l in r if abs(l)!=abs(t))
                    for l in sorted(near,key=lambda l:(-near[l],abs(l),l)):
                        if safe(R,D,c,(t,l),w):
                            chosen=t,l
                            break
                    if chosen:break
        if chosen is None:return plans,c
        plans.append((c,chosen))
        R.append(c)
    return plans,None
def apply(x,program):
    y=x.copy()
    for c,P in program:
        if not valid(y,[c]):
            assert P
            y.update({abs(t):t>0 for t in P})
    return y
def lower(V,C,D,P,M,w):
    G=[c for c,a in P]
    bad={-l for c,a in P if a for l in c}
    tight=sum(len(a)>1 for c,a in P)
    assert tight<=1
    special={abs(t) for c,a in P if len(a)>1 for t in c}
    seeds=[tuple(v) for v in D.values() if any(abs(t) in special for t in v)]+[()]
    for pin in seeds:
        x=model(V,C,tuple(-t for t in sorted(bad|set(pin))),M,w)
        if x is None:continue
        y=apply(x,P)
        assert valid(x,C) and valid(y,C+G) and apply(y,P)==y and labels(x,D)==labels(y,D)
        H=C+G
        for pair in D.values():
            H+=([(t,) for t in pair] if all(holds(x,t) for t in pair) else [tuple(-t for t in pair)])
        fixed,rows=simplify_units(H,w)
        diff={abs(t) for t in fixed if not holds(x,t)}
        pack=[]
        touched=set(diff)
        for c in rows:
            if not valid(x,[c]) and touched.isdisjoint(map(abs,c)):
                touched.update(map(abs,c))
                pack.append(c)
        bound=len(diff)+len(pack)
        k=len({abs(t) for c,a in P for t in a})
        assert bound<=sum(x[i]!=y[i] for i in V)<=k
        print("bounds",pin,k,bound,sorted(diff),pack,sorted(i for i in V if x[i]))
        if bound==k:return True
    return False

def tiny():
    T=[(1,),(-1,),(2,),(-2,),(1,2),(-1,2),(1,-2),(-1,-2),(1,-1),(1,1),(1,TRUE)]
    w=Work()
    yes=no=0
    for c,row,d in product(T[:8],T,T):
        for P in T[:8]:
            if set(P).isdisjoint(c):continue
            ok=safe([row],{0:d},c,P,w)
            for a,b in product([True,False],repeat=2):
                x={1:a,2:b}
                if not valid(x,[row]):continue
                y=apply(x,[(c,P)])
                if not valid(y,[row,c]) or labels(x,{0:d})!=labels(y,{0:d}):
                    assert not ok
                    no+=1
                    break
            else:yes+=1
    print('tiny',yes,no,dict(w))

if __name__=='__main__':
    tiny()
    laws=guards()
    for pair,V,C,E,D,M in formulas():
        G=laws[pair]
        if not G:continue
        for layer,F in enumerate([C,C+E]):
            w=Work()
            P,f=search(F,D,G,w)
            print('program',*pair,layer,P,f,dict(w))
            if f:continue
            w=Work()
            print('sharp',*pair,layer,lower(V,F,D,P,M,w),dict(w))
