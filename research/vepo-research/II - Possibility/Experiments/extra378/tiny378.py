from protect374 import *
for n in (0,1,2,8,40):
    X=list(range(3,n+3))
    C=[(-2,1)]+[c for x in X for c in [(-2,x),(-x,1)]]
    m=compute(X+[1,2],C,{1,2},Work())
    expected={frozenset():1,frozenset({1}):2**n,frozenset({1,2}):1}
    assert m==expected
    if n<=8:
        d=Counter()
        for a in product([0,1],repeat=n+2):
            S={i for i,b in enumerate(a,1)if b}
            if valid(S,C):d[frozenset(S&{1,2})]+=1
        assert d==m
    print(n,m)
