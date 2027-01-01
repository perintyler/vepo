from pools391 import *
from detour import valid
R=[(-1,2),(-2,3),(-3,1,4),(-3,-4,5)]
F=[{i for i,b in enumerate(s,1)if b}for s in product([0,1],repeat=5)]
X={4};Y={1,2,3}
states=[S for S in F if valid(S,R)and 5 not in S]
assert X in states and Y in states and not any(0<len(S&Y)<3 for S in states)
assert pools(R,{1,2,3},Work())==[((1,2,3),frozenset([4]))]
for i in [5,3,2,1,4,5]:
    X^={i}
    assert valid(X,R)
assert X==Y
print('guard insufficient',len(states))
