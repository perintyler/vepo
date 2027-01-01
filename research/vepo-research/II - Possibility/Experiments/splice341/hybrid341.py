from cuts340 import *
def hybrid(C,T,U,w):
    inner=either(delta(i)for i in sorted(T))
    outer=either(delta(i)for i in sorted(U-T))
    rows=[]
    w.charge("cross",sum(map(len,C)))
    for c in C:
        ids={abs(i)for i in c}&U
        if ids&T and ids-T:rows.append(c)
    for sign in (True,False):
        fails=either(both(inv(xlit(i,U,(abs(i)in T)==sign))for i in c)for c in rows)
        yield f'(assert (=> (and {inner} {outer}) {fails}))'
def rejected(X,Y,C,T):
    D=X^Y
    assert D&T and D-T
    def valid(S):return all(any((abs(i)in S)==(i>0)for i in c)for c in C)
    return valid(X^(D&T)) or valid(Y^(D&T))
