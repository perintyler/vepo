from itertools import product,combinations
from functools import lru_cache
from collections import Counter

def finish(a,x):
    i=0
    for c in a:
        i=x.index(c,i)+1
    return i

@lru_cache(None)
def down(x):
    return frozenset(''.join(z) for k in range(len(x)+1) for z in combinations(x,k))

def common(X):
    return frozenset.intersection(*(down(x) for x in X))

def times(A,B):
    return frozenset(a+b for a in A for b in B)

def splits(D):
    m=max(D,key=lambda x:(len(x),x))
    for i in range(1,len(m)):
        u,v=m[:i],m[i:]
        A=frozenset(x for x in D if x+v in D)
        B=frozenset(y for y in D if u+y in D)
        if times(A,B)==D:
            yield A,B

@lru_cache(None)
def factor(D):
    if len(D)==1:
        return ()
    for A,B in splits(D):
        return (A,)+factor(B)
    return (D,)

def limits(x,A,B):
    i=max(finish(a,x) for a in A)
    j=len(x)-max(finish(b[::-1],x[::-1]) for b in B)
    assert i<=j
    return range(i,j+1)

def release(X,D):
    if len(D)==1:
        return []
    for A,B in splits(D):
        cuts=[limits(x,A,B).start for x in X]
        P={x[:i] for x,i in zip(X,cuts)}
        Q={x[i:] for x,i in zip(X,cuts)}
        assert common(P)==A and common(Q)==B
        return [P]+release(Q,B)
    return [set(X)]

def realize(D,S):
    # Build one common superword per bounded obstruction.
    m=max(map(len,D))
    for k in range(1,m+2):
        for letters in product(S,repeat=k):
            z=''.join(letters)
            if z in D:
                continue
            if any(z[:i]+z[i+1:] not in D for i in range(k)):
                continue
            out=''
            for j,c in enumerate(z):
                out+=''.join(t for t in S if t!=c)*m
                if j+1<k:
                    out+=c
            yield out

def test():
    C=Counter()
    words=[''.join(t) for i in range(4) for t in product('ab',repeat=i)]
    families=[p for k in range(1,4) for p in combinations(words,k)]
    small=[p for k in range(1,3) for p in combinations(words,k)]
    for X in families:
        D=common(X)
        stages=release(X,D)
        assert tuple(map(common,stages))==factor(D)
        C['before']+=sum(map(len,X))
        C['after']+=sum(len(x) for stage in stages for x in stage)
        C['menus']+=1
        for A,B in splits(D):
            for cuts in product(*(range(len(x)+1) for x in X)):
                P=common([x[:i] for x,i in zip(X,cuts)])
                Q=common([x[i:] for x,i in zip(X,cuts)])
                assert (P==A and Q==B)==all(i in limits(x,A,B) for x,i in zip(X,cuts))
                C['cuts']+=1
    for X,Y in product(small,repeat=2):
        A,B=common(X),common(Y)
        D=times(A,B)
        assert D==common([x+y for x in X for y in Y])
        assert factor(D)==factor(A)+factor(B)
        C['pairs']+=1
    # At height two all binary downsets, without enumerating huge powersets.
    for tag in range(1,128):
        D=frozenset().union(*(down(w) for j,w in enumerate(words[:7]) if tag>>j&1))
        X=list(realize(D,'ab'))
        assert common(X)==D
        C['realized']+=1
    for n in range(1,6):
        s='abcde'[:n]
        E=list(combinations(s,2))
        for bits in range(1<<len(E)):
            X=[s]+[s.replace(i,'')+s.replace(j,'') for h,(i,j) in enumerate(E) if bits>>h&1]
            D=common(X)
            expected={w for w in down(s) if all(not (i in w and j in w) for h,(i,j) in enumerate(E) if bits>>h&1)}
            assert D==expected
            for k in range(1,n+1):
                def fits(w):
                    t=iter(s[::-1]*(k-1))
                    return all(ch in t for ch in w)
                assert all(map(fits,D))==(max(map(len,D))<k)
                C['clique']+=1
    print(C)
if __name__=='__main__':
    test()
