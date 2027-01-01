"""Check a binary fork directly against all two-input, two-target partial rows."""
from collections import Counter
from itertools import product


def trial(matrix):
    x,y=matrix[:2],matrix[2:]
    def total(word):
        return {i:sum(row[i] for row in word) for i in (0,1)
                if all(row[i] is not None for row in word)}

    def pick(word):
        t=total(word)
        return min(t,key=lambda i:(t[i],i),default=None)

    def code(n):
        t=total([x]*n)
        # With two candidates, y either excludes one, strictly favors one,
        # or leaves their order alone. Seven copies swamp every deficit <= 6.
        live={pick([x]*n+[y]*j) for j in (0,1,7)}-{None}
        return {i:t[i]-min(t.values()) for i in live}

    def different(extra):
        return pick([x]*2+extra)!=pick([x]*3+extra)

    def fork(a,b,k):
        return tuple(min([d+r for d,r in ((a[i],1+k),(b[i],1))
                          if d is not None], default=None) for i in (0,1))

    same=code(2)==code(3)
    old=any(different([x]*i+[y]*j) for i in range(6) for j in range(8))
    switched=any(different([x]*i+[fork(a,b,k)]) for i in range(6)
                 for a,b in ((x,y),(y,x)) for k in range(10))
    assert same == (not old and not switched), (matrix,code(2),code(3))
    if same and len(code(2))<len(total([x]*2)):
        return "discard"
    return "equal" if same else "old" if old else "fork"


if __name__=="__main__":
    counts=Counter(trial(m) for m in product((None,0,1,2),repeat=4))
    assert len(counts)==4
    assert trial((1,2,None,1))=="fork"
    assert trial((2,1,1,None))=="fork"
    assert trial((1,2,1,2))=="discard"
    print(counts)
