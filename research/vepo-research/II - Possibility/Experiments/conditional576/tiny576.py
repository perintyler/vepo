from low576 import *
from random import Random
r=Random(576)
def subsets(S):
    seq=sorted(S)
    for z in range(1<<len(S)):
        yield frozenset(i for k,i in enumerate(seq) if z>>k&1)
def brute(Q,W,S):
    return min(sum(W[i] for i in Y) for Y in subsets(range(len(W))) if all(Y.intersection(P) for D,P in Q if D<=S))
def split(Q,W,S,w):return sum(hit([P for D,P in L if D<=S],W,w)[0] for L,H,F in linked(Q))
a,b,c=range(3)
q=[(frozenset(D),P) for D,P in [([a],[0]),([b],[0,1]),([c],[2]),([a,b,c],[1])]]
assert [brute(q,[1]*3,S) for S in subsets(range(3))]==[0,1,1,1,1,2,2,3]
w=Work()
for t in range(100):
    W=[r.randint(1,8) for i in range(6)]
    Q=[(frozenset(r.sample(range(4),r.randrange(4))),tuple(r.sample(range(6),r.randint(1,3)))) for i in range(12)]
    for S in subsets(range(4)):
        assert brute(Q,W,S)==split(Q,W,S,w)
print('checks',1600,dict(w))
