from resfix585 import *
w=Work()
r=Random(585)
total=0
def rem(Q,W,P):
    return hit([c for c in Q if P.isdisjoint(c)],W,w)[0]
W=[1,1,1]
Q=[(0,1),(0,2)]
assert [rem(Q,W,P) for P in [set(),{1},{2},{1,2}]]==[1,1,1,0]
for t in range(100):
    W=[r.randint(1,8) for i in range(6)]
    Q=[tuple(r.sample(range(6),r.randint(1,4))) for _ in range(7)]
    v,k,y=hit(Q,W,w)
    for S in range(64):
        P=set(bits(S))-set(y)
        u=rem(Q,W,P)
        for j in P:
            assert u<=rem(Q,W,P-{j})<=v
            total+=1
print('edges',total,dict(w))
