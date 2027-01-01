from lift586 import *
Q=[(frozenset([1]),(0,1)),(frozenset([2]),(1,))]
w=Work()
test,e,r=oracle(Q,[1,1],w)
assert not test(1)
def ok(D,Q,W,P):
    R=[p for S,p in Q if S<=D]
    return hit(R,W,w)[0]==hit([p for p in R if not P.intersection(p)],W,w)[0]
assert ok(set(),Q,[1,1],{0}) and ok({1,2},Q,[1,1],{0}) and not ok({1},Q,[1,1],{0})
g=Random(586)
for _ in range(60):
    W=[g.randint(1,5) for i in range(5)]
    Q=[(frozenset(g.sample(range(3),g.randrange(3))),tuple(g.sample(range(5),g.randint(1,2)))) for i in range(6)]
    test,e,r=oracle(Q,W,w)
    for P in range(32):
        assert test(P)==all(ok(set(bits(D)),Q,W,set(bits(P))) for D in range(8))
print('all',1920,dict(w))
