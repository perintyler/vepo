from routable858 import *
from random import Random
rng=Random(857)
ops=Budget()
def test(weights,rules,b):
    V=set(weights)
    def good(S):return all(not n<=S or p&S for n,p in rules)
    values=[{i for i in V if s>>(i-1)&1} for s in range(1<<len(V))]
    feasible=[S for S in values if good(S)]
    def reach(states,reverse):
        out=[]
        for S in states:
            ops.charge('oracle',len(out))
            if not out or any((S<=P if reverse else P<=S) and sum(weights[i] for i in S^P)<=b for P in out):out.append(S)
        return out
    lo=reach(feasible,False);hi=reach(feasible[::-1],True)
    clauses=cuts(weights,rules,b,ops)
    for T in values:
        assert (good(T) and valid({i:i in T for i in V},clauses))==(T in lo and T in hi)
        z=ordered(weights,rules,b,T,ops)
        assert (z is not None)==(T in lo and T in hi)
        if z is not None:
            S=set()
            for steps,goal in zip(z,[T,V]):
                for g in steps:
                    assert g and not S&g and sum(weights[i] for i in g)<=b
                    S.update(g)
                    assert good(S)
                assert S==goal

test({1:1,2:1,3:1},[({2},{1}),({1},{2,3})],1)
for _ in range(170):
    weights={i:rng.randrange(1,4) for i in range(1,7)}
    rules=[]
    for _ in range(7):
        a,b,c,d=rng.sample(list(weights),4)
        rules.append(({a,b} if rng.randrange(2) else {a},{c,d} if rng.randrange(2) else {c}))
    test(weights,rules,rng.randrange(1,7))
print(dict(ops))
