from envelope import *
from itertools import combinations
from free import common,down
from random import Random

def obs(X):
    return common(X),frozenset().union(*(down(w) for w in X))

def trial(X,c):
    X=tuple(sorted(X))
    m=len(X)
    low=(0,)*m
    high=tuple(map(len,X))
    G,H=obs(X)
    M=maxima(X)
    b=may(X,c)
    legal=[]
    mcuts=set()
    for k in product(*(range(n+1) for n in high)):
        c['cuts']+=1
        assert c['cuts']<=500000
        Y=recombine(X,(low,k,high))
        U,V=obs(Y)
        assert ok(b,k)==(V==H),(X,k)
        if V==H:
            c['may']+=1
            mcuts.add(tuple(i for i,x in zip(k,X) if x in M))
            if len(M)==m:
                assert Y==set(X)
            if m==2:
                assert G==U
            if U!=G and 'fail' not in c:
                print('may_only',X,k,Y)
                c['fail']=1
        if G==U and H==V:
            legal.append(k)
            c['joint']+=1
        if Y==set(X):
            c['exact']+=1
    assert mcuts==set(prime(sorted(M)))
    assert recombine(sorted(M),prime(sorted(M)))==M
    for a,d in product(legal,repeat=2):
        if a!=d and all(x<=y for x,y in zip(a,d)):
            c['chains']+=1
            Y=recombine(X,(low,a,d,high))
            U,V=obs(Y)
            if U!=G or V!=H:
                c['bad']+=1
                if c['bad']==1:
                    print('chain',X,a,d,Y)
    c['cases']+=1
s=[''.join(t) for i in range(4) for t in product('ab',repeat=i)]
c=Counter()
for k in range(1,4):
    for X in combinations(s,k):
        trial(X,c)
print('tiny',c)
rng=Random(600)
for k in range(350):
    X={''.join(rng.choices('abc',k=rng.randint(1,5))) for _ in range(3)}
    trial(X,c)
print('all',c)

X=['babab','baab','b']
a=(2,2,0)
d=(3,2,1)
for cut in (a,d):
    assert obs(recombine(X,[(0,0,0),cut,(5,4,1)]))==obs(X)
assert obs(recombine(X,[(0,0,0),a,d,(5,4,1)]))!=obs(X)
assert all(not (embeds('baab'[:i],'ba') and 'baab'[i:j]=='b' and embeds('baab'[j:],'ab'))
           for i,j in product(range(5),repeat=2) if i<=j)
print('nonlift',X)
for groups in ([['a','b'],['ba','ab'],['c']], [['aab','ba'],['c','db'],['xy','yx']], [['a','b']]*10):
    words=sorted({''.join(t) for t in product(*groups)})
    cuts=prime(words)
    assert recombine(words,cuts)==set(words)
    print(len(words),len(cuts)-1,sum(map(len,words)),sum(len(w) for g in slices(words,cuts) for w in g))
