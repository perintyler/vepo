from itertools import permutations
from random import Random
from functools import cache
def peel(S,H,d):
    reverse=[]
    while S:
        for k in sorted(S):
            if len(S)+d(S-{k},k)<=H:
                reverse.append(k)
                S=S-{k}
                break
        else: return None
    return tuple(reversed(reverse))

def solve(U,H,S,W,f):
    @cache
    def dfs(P,D):
        if P==S: return True
        return any(len(P)+1+W(P,frozenset([k]),f-1)<=H and dfs(P|{k},D) for k in S-P)
    return dfs(frozenset(),frozenset())

r=Random(6101)
cases=probes=0
for _ in range(140):
    n=r.randint(3,7)
    U=frozenset(range(n))
    supports=[frozenset(r.sample(range(n),r.randint(1,n-1))) for j in range(7)]
    S=r.choice(supports)
    S=S|frozenset(r.sample(range(n),r.randint(0,n)))
    H=r.randint(len(S),n)
    def d(P,k): return min([len(a-P) for a in supports if k not in a]+[99])
    order=peel(S,H,d)
    def ok(q):
        global probes
        P=set()
        for k in q:
            probes+=1
            assert probes<=10**6
            if len(P)+1+d(P,k)>H: return False
            P.add(k)
        return True
    assert order is None or ok(order)
    exist=any(ok(q) for q in permutations(sorted(S)))
    assert exist==(order is not None)
    assert exist==solve(U,H,S,lambda P,D,f:d(P,next(iter(D))),1)
    cases+=exist
print('eligible',cases,'probes',probes)
