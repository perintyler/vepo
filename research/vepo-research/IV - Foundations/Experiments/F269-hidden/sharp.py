from fractions import Fraction
from itertools import product
from collections import Counter
count=0
def tick():
    global count
    assert count<180000
    count+=1

def words(m):
    root=(0,*range(m))
    R=[m]
    P=[2]+R*2
    U=R*m
    def loop(seq):
        tick()
        s=list(root)
        for t in seq:
            u,*v=s[-m-1:]
            assert v.index(u)%2==0 and len(set(v))==m
            append=[v[t-1]]+v[:t-1]
            for x in append:
                assert s[::-1].index(x) in range(0,m+1,2)
                s.append(x)
                assert len(set(s[-m-1:]))==m
        assert tuple(s[-m-1:])==root
        return tuple(s[m+1:])
    def counts(w):return tuple(w.count(i) for i in range(m))
    def adjacent(i):return R*(m-i)+P*2+R*i
    loops=[loop(U)]+[loop(adjacent(i)) for i in range(m)]+[loop(P+adjacent(1)+P)]
    A=loop(U);B=loop(P*2)
    assert A+B!=B+A
    pivots={}
    basis=[]
    for q in loops:
        v=list(map(Fraction,counts(q)))
        assert all(x>0 and x%2==0 for x in v)
        for k,row in sorted(pivots.items()):v=[x-v[k]*y for x,y in zip(v,row)]
        if any(v):
            k=next(i for i,x in enumerate(v) if x)
            pivots[k]=[x/v[k] for x in v]
            basis.append(q)
    assert len(pivots)==m
    print('w',m+1,'rank',len(basis),'gadget',len(A+B))
    return root,A,B,basis

def label(w):
    times=Counter()
    out=[]
    for x in w:
        out.append((x,times[x]))
        times[x]+=1
    return tuple(out)

for m in range(4,19,2):
    root,A,B,basis=words(m)
    if m!=4:continue
    L=4
    D=set()
    even=None
    for a in product(range(L+1),repeat=m):
        prefix=root+A*L+sum((q*t for q,t in zip(basis,a)),())
        suffix=sum((q*(L-t) for q,t in zip(basis,a)),())+A*L
        d=tuple(prefix.count(i) for i in range(m))
        assert d not in D
        D.add(d)
        for gadget in [A+B,B+A]:
            tick()
            word=prefix+gadget+suffix
            w=label(word)
            if even is None:even=set(w[::2])
            assert even==set(w[::2])
            for i in range(m):
                pos=[j for j,x in enumerate(word) if x==i]
                assert all(y-x in (1,3,5) for x,y in zip(pos,pos[1:]))
    print('depths',len(D),'length',len(w))
    h=m+1
    x=label(A[-h:]+A+B+A[:h])
    y=label(A[-h:]+B+A+A[:h])
    assert set(x)==set(y)
    starts=[0]*m
    def edges(q):return {(a,b) for d in (1,3,5) for a,b in zip(q,q[d:])}
    E,F=edges(x),edges(y)
    limits=[1+sum(s==i for s,j in x) for i in range(m)]
    import math
    assert math.prod(limits)+count+200<180000
    overlap=Counter()
    for t in product(*(range(l) for l in limits)):
        tick()
        def violations(H):
            return {(a,b) for a,b in H if a[1]>=t[a[0]] and b[1]<t[b[0]]} or {None}
        if violations(E).isdisjoint(violations(F)):
            overlap[sum(t)]+=1
    print('localized',sum(overlap.values()),min(overlap),max(overlap),limits)
print('count',count)
