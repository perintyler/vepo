from cert523 import *
for i in range(4):
    for j in range(2,8):
        p=(1<<i)-1;q=((1<<j)-1)<<i
        C=list(bits(p))+[x|y for x,y in combinations(bits(q),2)]
        assert partition(C)==(p,q)
        R=[x for x in range(1<<(i+j)) if all(x&c for c in C)]
        assert {x for x in R if x.bit_count()==min(map(int.bit_count,R))}=={p|(q^b) for b in bits(q)}
# encoder knows a choice among two contexts, can signal one of three strict actions.
R=list(product(range(3),repeat=2))
for flag in range(2):
    for pair in R:assert pair[flag] in range(3)
assert len(set(R))==9
print('24 exhaustive clique cases, 9 strict pairs')
