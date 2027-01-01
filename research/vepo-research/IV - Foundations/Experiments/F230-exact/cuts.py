from itertools import combinations,product
ops=0
def step(n=1):
    global ops
    assert ops+n<=375000
    ops+=n
def mask(S):return sum(1<<i for i in S)
def subsets(S,r):
    for h in range(r+1):
        for Z in combinations(S,h):yield mask(Z)
def certify(P,X):
    n=len(P)
    full=(1<<n)-1
    C=[i for i in range(n) if X>>i&1]
    D=[i for i in range(n) if not (X>>i&1)]
    def down(s):
        out=s
        for i,p in enumerate(P):
            if s>>i&1:out|=p
        return out
    def allowed(t):
        return mask(i for i,p in enumerate(P) if not ((p|1<<i)&t))
    states=set()
    def interval(s,t):
        assert not down(s)&t
        forced=down(s)
        free=X&allowed(t)&~forced
        start=forced|(down(free)&~free)
        assert down(start)==start and not start&t
        return start,free
    def row(s,t):
        base,free=interval(s,t)
        states.update([base,base|free])
        for j in range((len(C)-1).bit_length()):
            cut=mask(x for i,x in enumerate(C) if i>>j&1)&free
            states.update([base|cut,base|(free^cut)])
    edges={(a,b) for a in D for b in D if not down(1<<a)&(1<<b)}
    mixed=set()
    block=max(1,(len(D).bit_length()-1)//2)
    for i in range(0,len(D),block):
        groups={}
        for b in D:
            A=tuple(a for a in D[i:i+block] if (a,b) in edges)
            if A:groups.setdefault(A,[]).append(b)
        for A,B in groups.items():
            top,bottom=mask(A),mask(B)
            left=down(top)&X
            right=X&~allowed(bottom)
            assert not left&right
            for a in A:row(1<<a,bottom)
            for b in B:row(top,1<<b)
            for a,b in product(A,B):
                assert (a,b) not in mixed
                mixed.add((a,b))
                v,f=interval(1<<a,1<<b)
                states.add(v|(right&f))
    assert edges==mixed
    assert all(down(s)==s for s in states)
    for a,b in edges:
        for x in C:
            for y in C:
                if x==y:continue
                step()
                need=(1<<a)|(1<<x)
                omit=(1<<b)|(1<<y)
                if not down(need)&omit:
                    assert any(s&need==need and not s&omit for s in states)
    Dcuts=list(subsets(D,4))
    for need in Dcuts:
        for omit in Dcuts:
            if down(need)&omit or (need|omit).bit_count()>4:continue
            step()
            base,free=interval(need,omit)
            assert free==(X&allowed(omit)&~down(need))
            assert down(base|free)==base|free
    return len(edges)
for n in range(2,6):
    pairs=list(combinations(range(n),2))
    orders=set()
    for serial in range(1<<len(pairs)):
        step()
        P=[0]*n
        for i,(a,b) in enumerate(pairs):
            if serial>>i&1:P[b]|=P[a]|(1<<a)
        orders.add(tuple(P))
    peak=0
    for P in sorted(orders):
        independent=[x for x in range(1<<n) if all(not p&x for i,p in enumerate(P) if x>>i&1)]
        w=max(x.bit_count() for x in independent)
        if 2*w<n:continue
        for x in independent:
            if x.bit_count()==w:peak=max(peak,certify(P,x))
    print(n,peak,ops)
from random import Random
rand=Random(230)
for trial in range(30):
    n=14
    P=[0]*n
    for a,b in combinations(range(n),2):
        if 3<=a<b<10:continue
        if rand.randrange(4)==0:P[b]|=P[a]|(1<<a)
    certify(P,mask(range(3,10)))
print('larger',ops)
