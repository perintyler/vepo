from itertools import product
from collections import Counter
from random import Random
rng=Random(273)
def config(a):
    for j in range(a,3*a):
        yield from ((j,u,t,v) for u,t,v in product(range(a+1),range(a),range(a*a+1)))
def macro(a,j,u,t,v):
    ab=''
    for i in range(4*a):
        h=u if i==j else 0
        ab+='AAB'*h+'ABB'*(a-h)+'AB'*a+'AAB'*(a-h)+'ABB'*h
    z=j*8*a+3*a+2*t
    w=''
    for i,x in enumerate(ab):
        if i==z:k=len(w)
        w+=x
        if i<v:w+='C'
        if not(i>=len(ab)-2*v and i%2==1):w+='C'
    assert w[k:k+2]=='AC'
    return w,w[:k]+'CA'+w[k+2:],k
def counts(w):return tuple(w.count(x) for x in 'ABC')
def assignment(w):
    out=[];freq=[0]*3
    for z in w:
        i='ABC'.index(z)
        out.append((i,freq[i]));freq[i]+=1
    return out
def ab_reply(a,T):
    A,B,C=T
    for i in range(1,4*a):
        h=4*a*i
        if A<h<B:return ((0,h-1),(1,h))
        if B<h<A:return ((1,h-1),(0,h))
    ab=('ABB'*a+'AB'*a+'AAB'*a)*(4*a)
    labels=assignment(ab)
    for x,y in zip(labels,labels[1:]):
        if T[x[0]]<=x[1] and T[y[0]]>y[1]:return x,y
def common_valid(T,p,q):
    x,y=T
    return 0<p[y]-p[x]<=100 and 0<q[y]-q[x]<=100
def bound(a):return 2*a*(a+1)*a*(a*a+1)
reserve=sum(bound(a)*(2+(10)) for a in range(1,5))
print('reserve',reserve)
assert reserve+330232<=410000
count=0
for a in range(1,5):
    H=32*a*a
    special=Counter()
    checks=0
    for j,u,t,v in config(a):
        count+=2;assert count<=reserve
        w,b,k=macro(a,j,u,t,v)
        targets={counts(w[:k+1]),counts(b[:k+1])}
        assert len(targets)==2
        special.update(targets)
        for q in w,b:
            assert counts(q)==(16*a*a,16*a*a,32*a*a)
            for x in 'ABC':
                pos=[-1]+[i for i,z in enumerate(q) if z==x]+[len(q)]
                assert max(y-x for x,y in zip(pos,pos[1:]))<=30
        p,r=[{x:i for i,x in enumerate(assignment(order))} for order in (w,b)]
        swapped=tuple(assignment(w)[k:k+2])
        assert all(common_valid((x,y),p,r) for x,y in zip(assignment(w),assignment(w)[1:])
                   if (x,y)!=swapped)
        cuts=product(range(H+1),repeat=3) if False else [
             (rng.randrange(H//2+1),rng.randrange(H//2+1),rng.randrange(H+1)) for _ in range(10)]
        for T in cuts:
            count+=1
            assert count<=reserve
            if max(T[:2])>H//2:continue
            if all(4*a*j<=x<=4*a*(j+1) for x in T[:2]):continue
            pair=ab_reply(a,T)
            if pair is None:continue
            assert common_valid(pair,p,r)
            checks+=1
    assert max(special.values())<=2
    print('case',a,'pairs',bound(a),'separators',len(special),'max',max(special.values()),'shield',checks)
print(count)
