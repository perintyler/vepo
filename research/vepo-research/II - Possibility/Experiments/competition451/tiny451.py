from priority451 import *
from drop451 import eligible as wrong
C={0:{},1:{}}
assert wrong(C,0,set(),Work())==[1] and eligible(C,0,set(),Work())==[0]
print("initial tie reversed")
F={0:{0:3},1:{1:4},2:{0:4,1:-4}}
assert eligible(F,1,set(),Work())==[0,1,2]
assert all(min(range(3),key=lambda i:sum(z for m,z in F[i].items() if m&x==m))!=0 for x in (0,1))
L=Work()
r=Random(451)
for _ in range(100):
    R={i:{r.randrange(128):r.randint(-10,10) for _ in range(8)} for i in range(5)}
    P=eligible(R,127,set(),L)
    for d in range(128):
        def key(i):return sum(c for x,c in R[i].items() if x&d==x),i
        assert min(R,key=key)==min(P,key=key)
print(12800,dict(L))
