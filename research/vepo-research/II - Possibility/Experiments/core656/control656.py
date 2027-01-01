from domains656 import *
from test649 import cases,exhaustive
from repair_rules import toggle
def shrink(plan,full,mandatory,G,D,K,w):
    current=set(full)
    def walk(block):
        nonlocal current
        if trial(plan,current-set(block),G,D,K,w):
            current.difference_update(block)
        elif len(block)>1:
            m=len(block)//2
            walk(block[:m])
            walk(block[m:])
    walk(sorted(current-mandatory))
    assert trial(plan,current,G,D,K,w)
    return current
for p,V,B,T,G,D,K,plan in coredata():
    w=Work()
    A={r for r in T|B if scope(r)&pin(plan)}
    try:
        X=shrink(plan,T|B,A,G,D,K,w)
        print('deletion',p,len(X),len(B),len(X&B),dict(w))
    except OverflowError as e:print('unknown',p,e,dict(w))
def direct(F,G,D,K):
    out=dict()
    for x,a in exhaustive(5,F,G,D,K):out[tuple(x.values())]=a
    return out
c=Counter()
for F,G,D,K in cases(5,500):
    index=Frontier(F,G,D,K)
    if index._indices is None:continue
    base=direct(F,G,D,K)
    touched={i for a in base.values() for masks in a.values() for S in masks for i in S}
    U=sorted(set(range(1,6))-touched)
    if not U:continue
    row=tuple(((-1)**j)*i for j,i in enumerate(U))
    new=direct(F+[row],G,D,K)
    assert all(base[x]==a for x,a in new.items())
    c['tests']+=1
    c['retained']+=len(new)
    c['lost']+=len(base)-len(new)
print('tiny',c)
base=direct([],[(1,2)],{},[(0,(1,),1),(0,(2,),2)])
new=direct([(-1,)],[(1,2)],{},[(0,(1,),1),(0,(2,),2)])
x=(False,)*5
assert set(base[x])=={(1,1,1)} and set(new[x])=={(1,1,2)}
print('promoted',base[x],new[x])
