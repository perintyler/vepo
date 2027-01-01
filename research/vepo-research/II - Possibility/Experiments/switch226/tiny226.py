from switch226 import *
from atomic_groups import Groups

def check(g,s,T,h,k):
    f=Flow()
    w=Work()
    U=[x for x in range(g.universe+1)if all(not g.pred[b]&~x for b in bits(x))]
    old,A=linear(g,T,h,w)
    v,p=cut(g,s,A,k,f)
    a,b=measure(g,s,T,h,p)
    opt,q=dp(s,T,h,U,k,w)
    assert opt==a+b*k==old-v
    return opt,len(U),w['transitions'],f.arc_visits

rng=Random(226)
rows=[]
for it in range(63):
    d=rng.randrange(1,7)
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(d)for i in range(j)if rng.randrange(4)==0])
    s=[rng.randrange(1,6)for i in g.ids]
    T=[(rng.randrange(16),rng.randrange(16),rng.randrange(30),1<<rng.randrange(d))for _ in range(10)]
    h=[rng.randrange(16)for _ in range(rng.randrange(1,5))]
    rows.append(check(g,s,T,h,rng.randrange(8)))
g=Groups([0,1,2],[(-2,1),(-3,1)])
T=[(0,1,7,1),(2,0,7,2),(2,0,1,4)]
h=[1,2]
s=[1]*3
B,_,_=prepare(g,T,2,Work())
assert B==[0,7]
rows.append(check(g,s,T,h,2))
assert rows[-1][0]==5 and dp(s,T,h,B,2,Work())[0]==6
print(len(rows),list(map(sum,zip(*rows))),rows[-1])
